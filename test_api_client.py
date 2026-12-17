import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import MagicMock, patch

import requests

import api_client
from api_client import ApiError, get_ip_location, get_route_info

MAPQUEST_URL = "https://www.mapquestapi.com/directions/v2/route"


def fake_response(payload, status=200):
    resp = MagicMock()
    resp.status_code = status
    resp.json.return_value = payload
    return resp


class RouteTests(unittest.TestCase):
    @patch('api_client.requests.get')
    def test_returns_distance_on_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            'route': {'distance': 5.4, 'formattedTime': '00:08:32'}}
        result = get_route_info('Manila', 'Quezon City')
        self.assertEqual(result['distance'], 5.4)
        self.assertIn('formattedTime', result)

    @patch.dict(os.environ, {"MAPQUEST_KEY": "abc"})
    @patch('api_client.requests.get')
    def test_route_sends_key_and_locations(self, mock_get):
        mock_get.return_value = fake_response(
            {'route': {'distance': 1.0, 'formattedTime': '00:01:00'}})
        get_route_info('Manila', 'Quezon City')
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], MAPQUEST_URL)
        self.assertEqual(kwargs['params'], {
            'key': 'abc', 'from': 'Manila', 'to': 'Quezon City', 'unit': 'm'})
        self.assertEqual(kwargs['timeout'], 10)

    @patch('api_client.requests.get')
    def test_route_metric_unit(self, mock_get):
        mock_get.return_value = fake_response(
            {'route': {'distance': 8.7, 'formattedTime': '00:08:32', 'fuelUsed': 0.5}})
        result = get_route_info('Manila', 'Quezon City', unit='k')
        self.assertEqual(mock_get.call_args.kwargs['params']['unit'], 'k')
        self.assertEqual(result['unit'], 'k')
        self.assertEqual(result['fuelUsed'], 0.5)

    @patch('api_client.requests.get')
    def test_route_bad_location_raises(self, mock_get):
        mock_get.return_value = fake_response(
            {'info': {'statuscode': 402, 'messages': ['x']}})
        with self.assertRaises(ApiError):
            get_route_info('Nowhere', 'Nowhere else')

    @patch('api_client.requests.get')
    def test_route_http_error_raises(self, mock_get):
        mock_get.return_value = fake_response({}, status=403)
        with self.assertRaises(ApiError):
            get_route_info('Manila', 'Quezon City')

    @patch('api_client.requests.get')
    def test_network_error_hides_api_key(self, mock_get):
        mock_get.side_effect = requests.ConnectionError('failed: https://x/?key=SECRET')
        with self.assertRaises(ApiError) as ctx:
            get_route_info('Manila', 'Quezon City')
        self.assertNotIn('SECRET', str(ctx.exception))

    @patch('api_client.requests.get', side_effect=requests.ConnectionError)
    def test_route_network_error_raises(self, mock_get):
        with self.assertRaises(ApiError):
            get_route_info('Manila', 'Quezon City')

    @patch('api_client.requests.get')
    def test_route_non_json_body_raises(self, mock_get):
        resp = fake_response({})
        resp.json.side_effect = ValueError("not json")
        mock_get.return_value = resp
        with self.assertRaises(ApiError):
            get_route_info('Manila', 'Quezon City')

    @patch('api_client.requests.get')
    def test_route_null_info_raises_api_error(self, mock_get):
        mock_get.return_value = fake_response({'info': None})
        with self.assertRaises(ApiError):
            get_route_info('Manila', 'Quezon City')


class IpTests(unittest.TestCase):
    @patch('api_client.requests.get')
    def test_ip_location_parses_fields(self, mock_get):
        mock_get.return_value = fake_response({
            'ip': '8.8.8.8', 'city': 'Manila', 'region': 'Metro Manila',
            'country_name': 'Philippines', 'latitude': 14.6, 'longitude': 121.0,
            'org': 'Example Org'})
        result = get_ip_location('8.8.8.8')
        self.assertEqual(result['city'], 'Manila')
        self.assertEqual(result['country_name'], 'Philippines')
        self.assertEqual(mock_get.call_args.args[0], 'https://ipapi.co/8.8.8.8/json/')
        self.assertEqual(mock_get.call_args.kwargs['timeout'], 10)

    @patch('api_client.requests.get')
    def test_ip_location_own_ip_url(self, mock_get):
        mock_get.return_value = fake_response({'ip': '1.2.3.4'})
        get_ip_location('')
        self.assertEqual(mock_get.call_args.args[0], 'https://ipapi.co/json/')

    @patch('api_client.requests.get')
    def test_ip_location_error_flag_raises(self, mock_get):
        mock_get.return_value = fake_response({'error': True, 'reason': 'RateLimited'})
        with self.assertRaises(ApiError):
            get_ip_location('8.8.8.8')


class MainTests(unittest.TestCase):
    @patch('api_client.get_route_info')
    def test_main_route_prints_and_returns_0(self, mock_route):
        mock_route.return_value = {
            'distance': 5.4, 'formattedTime': '00:08:32', 'fuelUsed': None, 'unit': 'm'}
        out = io.StringIO()
        with redirect_stdout(out):
            code = api_client.main(['route', 'Manila', 'Quezon City'])
        self.assertEqual(code, 0)
        self.assertIn('5.4', out.getvalue())
        self.assertIn('00:08:32', out.getvalue())

    @patch('api_client.get_route_info', side_effect=ApiError('boom'))
    def test_main_returns_1_on_api_error(self, mock_route):
        err = io.StringIO()
        with redirect_stderr(err):
            code = api_client.main(['route', 'A', 'B'])
        self.assertEqual(code, 1)
        self.assertIn('boom', err.getvalue())

    def test_main_route_missing_destination_returns_1(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = api_client.main(['route', 'A', '--metric'])
        self.assertEqual(code, 1)
        self.assertIn('usage', err.getvalue())


if __name__ == '__main__':
    unittest.main()
