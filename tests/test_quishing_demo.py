"""Integration demo: creates a case, a real demo login, and a ₹1 demo transfer.

Run explicitly with: python -m unittest discover -s tests -p test_quishing_demo.py
Requires the demo database and migrations 21 and 22. Changes remain in the demo DB.
"""
import io
import unittest
from datetime import datetime
from email.message import EmailMessage

import cv2

from app import app
from db import fetch_one
from quishing import extract_email


class QuishingDemoTest(unittest.TestCase):
    def test_email_html_and_invalid_upload(self):
        email = EmailMessage()
        email.set_content('Safe example')
        email.add_alternative('<a href="https://verify.example.invalid/login">Open</a>', subtype='html')
        self.assertIn(('Email URL', 'https://verify.example.invalid/login'), extract_email(email.as_bytes()))
        client = app.test_client()
        self.assertEqual(client.get('/analyst/incidents').status_code, 302)
        with client.session_transaction() as session:
            session['analyst_name'] = 'Integration test'
            session['analyst_last_activity'] = datetime.utcnow().isoformat()
        self.assertEqual(client.get('/analyst/incidents/demo-email').status_code, 200)
        response = client.post('/analyst/incidents', data={'customer_id':'1',
            'qr_image': (io.BytesIO(b'not an image'), 'bad.png')}, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'valid image', response.data)

    def test_end_to_end(self):
        qr = cv2.QRCodeEncoder_create().encode('http://127.0.0.1/login')
        qr = cv2.resize(qr, None, fx=10, fy=10, interpolation=cv2.INTER_NEAREST)
        ok, png = cv2.imencode('.png', qr)
        self.assertTrue(ok)
        email = EmailMessage()
        email['From'] = 'training@example.invalid'
        email['To'] = 'demo@example.invalid'
        email['Subject'] = 'Synthetic demo message'
        email.set_content('Review https://verify.example.invalid/account')
        email.add_attachment(png.tobytes(), maintype='image', subtype='png', filename='demo-qr.png')
        raw = email.as_bytes()
        self.assertEqual(len(extract_email(raw)), 2)
        analyst = app.test_client()
        with analyst.session_transaction() as session:
            session['analyst_name'] = 'Integration test'
            session['analyst_last_activity'] = datetime.utcnow().isoformat()
        response = analyst.post('/analyst/incidents', data={'customer_id': '1',
            'email_file': (io.BytesIO(raw), 'demo.eml')}, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 302)
        location = response.headers['Location']
        page = analyst.get(location)
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'verify.example.invalid', page.data)
        self.assertIn(b'127.0.0.1/login', page.data)

        customer = app.test_client()
        response = customer.post('/login', data={'username': 'CUST001', 'password': 'Maze@001'})
        self.assertEqual(response.status_code, 302)
        self.assertIn('/otp', response.headers['Location'])
        self.assertEqual(customer.post('/otp', data={'otp': '123456'}).status_code, 302)
        account = fetch_one("SELECT account_id FROM accounts WHERE customer_id=1 AND status='Active' ORDER BY account_id LIMIT 1")
        beneficiary = fetch_one("SELECT beneficiary_id FROM beneficiaries WHERE customer_id=1 AND status='Active' ORDER BY beneficiary_id LIMIT 1")
        self.assertTrue(account and beneficiary, 'Demo customer needs an active account and beneficiary')
        review = customer.post('/transfer', data={'mode':'UPI', 'sender_account_id':str(account['account_id']),
            'amount':'1', 'remarks':'Quishing integration test', 'receiver_kind':'saved',
            'beneficiary_id':str(beneficiary['beneficiary_id'])})
        self.assertEqual(review.status_code, 200)
        response = customer.post('/otp', data={'otp': '123456'})
        self.assertIn('/transfer/execute', response.headers.get('Location', ''))
        response = customer.get('/transfer/execute')
        self.assertEqual(response.status_code, 200, response.data[:500])
        page = analyst.get(location)
        self.assertIn(b'Login', page.data)
        self.assertIn(b'Transaction risk:', page.data)
        decision = analyst.post(location, data={'decision':'Under Review', 'notes':'Integration test'})
        self.assertEqual(decision.status_code, 302)
        self.assertIn(b'Integration test', analyst.get(location).data)
        analyst.post(location, data={'decision':'False Positive', 'notes':'Synthetic example'})
        result = analyst.get(location)
        self.assertIn(b'False Positive', result.data)
        self.assertIn(b'Under Review', result.data)


if __name__ == '__main__':
    unittest.main()
