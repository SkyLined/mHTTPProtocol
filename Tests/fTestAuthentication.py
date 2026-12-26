from mHTTPProtocol import cHeader;
from mHTTPProtocol.mAuthentication import foGetBasicAuthenticationHeader;

def fTestAuthentication(bRunFullTests):
  for (sUsername, sPassword, sbExpectedValue) in [
    ("user", "pass", b"Basic dXNlcjpwYXNz"),
    ("", "", b"Basic Og=="),
    ("J\u00f6hn", "p\u00e4ss:word", b"Basic SsO2aG46cMOkc3M6d29yZA=="),
  ]:
    oHeader = foGetBasicAuthenticationHeader(sUsername, sPassword);
    assert isinstance(oHeader, cHeader);
    assert oHeader.sbName == b"Authorization";
    assert oHeader.sbValue == sbExpectedValue;
