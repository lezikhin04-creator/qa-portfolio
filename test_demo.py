import sys, unittest, threading, json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'novamarket-rag'))
from novamarket_mvp.server import LiveHandler,ThreadingHTTPServer

class Contract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),LiveHandler)
        cls.url=f'http://127.0.0.1:{cls.server.server_port}'
        threading.Thread(target=cls.server.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
    def check(self,path,status,body=None,kind='application/json'):
        try:
            response=urlopen(Request(self.url+path,data=body,headers={'Content-Type':kind}),timeout=10)
        except HTTPError as error:
            response=error
        with response:
            self.assertEqual(response.status,status)
            self.assertEqual(response.headers['Cache-Control'],'no-store')
            if status==400:
                self.assertEqual(json.load(response),{'status':'invalid'})
    def test_home(self): self.check('/',200)
    def test_missing(self): self.check('/missing',404)
    def test_wrong_media(self): self.check('/analyse',403,b'{}','text/plain')
    def test_invalid_json(self): self.check('/analyse',400,b'{')
    def test_list(self): self.check('/analyse',400,b'[]')
    def test_profile(self): self.check('/analyse',400,b'{"profile":"unknown"}')
    # QA-01: proposed uniform validation contract, pending product decision.
    @unittest.expectedFailure
    def test_empty(self): self.check('/analyse',400,b'{}')
    def test_mobile(self):
        from playwright.sync_api import sync_playwright,expect
        with sync_playwright() as p:
            import os
            browser=p.chromium.launch(channel=os.getenv('QA_BROWSER') or None)
            page=browser.new_page(viewport={'width':390,'height':844})
            page.goto(self.url)
            field=page.locator('#question')
            expect(field).to_be_visible()
            field.fill('Как вернуть товар?')
            expect(field).to_have_value('Как вернуть товар?')
            self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
            browser.close()

if __name__=='__main__': unittest.main(verbosity=2)
