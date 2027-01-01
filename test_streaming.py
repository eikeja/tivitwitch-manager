"""Run with: python -m unittest -v test_streaming"""
import unittest
from unittest.mock import Mock

from flask import Flask

from streaming import _get_vod_playlist_response

BASE = 'https://cdn.example/abc/chunked/'


def rewrite(playlist):
    session = Mock()
    session.http.get.return_value.text = playlist
    with Flask(__name__).app_context():
        response = _get_vod_playlist_response(session, '123', BASE + 'index-dvr.m3u8')
    return response.get_data(as_text=True)


class VodPlaylistTest(unittest.TestCase):
    def test_fmp4_map_uris_become_absolute(self):
        self.assertEqual(
            rewrite('#EXTM3U\n'
                    '#EXT-X-MAP:URI="init-0.mp4"\n'
                    '#EXTINF:10.000,\n0.mp4\n'
                    '#EXT-X-MAP:BYTERANGE="720@0",URI="init-1.mp4"\n'
                    '#EXTINF:10.000,\n1.mp4\n'),
            '#EXTM3U\n'
            f'#EXT-X-MAP:URI="{BASE}init-0.mp4"\n'
            f'#EXTINF:10.000,\n{BASE}0.mp4\n'
            f'#EXT-X-MAP:BYTERANGE="720@0",URI="{BASE}init-1.mp4"\n'
            f'#EXTINF:10.000,\n{BASE}1.mp4')

    def test_ts_playlist_only_rewrites_segments(self):
        self.assertEqual(
            rewrite('#EXTM3U\n#EXT-X-VERSION:3\n#EXTINF:10.000,\n0.ts\n#EXTINF:10.000,\n1.ts\n#EXT-X-ENDLIST\n'),
            f'#EXTM3U\n#EXT-X-VERSION:3\n#EXTINF:10.000,\n{BASE}0.ts\n#EXTINF:10.000,\n{BASE}1.ts\n#EXT-X-ENDLIST')

    def test_absolute_map_uri_is_unchanged(self):
        line = '#EXT-X-MAP:URI="https://other.example/init-0.mp4?sig=a,b",BYTERANGE="720@0"'
        self.assertEqual(rewrite(line), line)


if __name__ == '__main__':
    unittest.main()
