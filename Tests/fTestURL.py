from mHTTPProtocol import cURL;
from mHTTPProtocol.mURL.cURL import grbProtocol, grbHostInURL;

def fTestURL(bRunFullTests):
  oURL = cURL.foFromBytesString(b"https://example.test/path");
  assert oURL.u0PortNumber is None and oURL.uPortNumber == 443;
  for uPortNumber in (0, 1, 443, 65535):
    oURL.uPortNumber = uPortNumber;
    assert oURL.uPortNumber == uPortNumber and oURL.u0PortNumber == uPortNumber;
    assert cURL.foFromBytesString(oURL.sbAbsolute).uPortNumber == uPortNumber;
  for xInvalidPort in (-1, 65536, None, "123"):
    try:
      setattr(oURL, "uPortNumber", xInvalidPort);
    except AssertionError:
      pass;
    else:
      raise AssertionError("Expected invalid port to be rejected: %r" % (xInvalidPort,));
    assert oURL.uPortNumber == 65535;
  oURL.u0PortNumber = None;
  assert oURL.u0PortNumber is None and oURL.uPortNumber == 443;

  oURL = cURL(
    sbProtocol = b"https",
    sbHost = b"example.test",
    s0Username = "user/name@\u00e9",
    s0Password = "p:/?%",
  );
  assert oURL.s0Username == "user/name@\u00e9";
  assert oURL.s0Password == "p:/?%";
  assert oURL.sb0Username == b"user%2Fname%40%C3%A9";
  assert oURL.sb0Password == b"p%3A%2F%3F%25";
  assert oURL.sbAuthority == b"user%2Fname%40%C3%A9:p%3A%2F%3F%25@example.test";
  oParsedURL = cURL.foFromBytesString(b"https://" + oURL.sbAuthority + b"/");
  assert oParsedURL.s0Username == oURL.s0Username and oParsedURL.s0Password == oURL.s0Password;
  oURL.s0Username = None;
  assert oURL.s0Username is None and oURL.s0Password == "p:/?%";
  oURL.s0Username = "";
  oURL.s0Password = None;
  assert oURL.s0Username == "" and oURL.s0Password is None;
  oURL.s0Password = "";
  assert oURL.s0Password == "";
  oURL.s0Username = oURL.s0Password = None;
  assert oURL.sbAuthority == b"example.test";
  for (sUsername, s0Password) in (
    ("user", "@start"), ("user", ""), ("", "password"), ("", None), ("", ""),
  ):
    oURL = cURL(sbProtocol = b"https", sbHost = b"example.test", s0Username = sUsername, s0Password = s0Password);
    oParsedURL = cURL.foFromBytesString(b"https://" + oURL.sbAuthority + b"/");
    assert (oParsedURL.s0Username, oParsedURL.s0Password) == (sUsername, s0Password);

  for sbProtocol in [b"http", b"https"]:
    assert grbProtocol.match(sbProtocol), \
        "grbHostInURL does not match %s" % repr(sbProtocol);
    for sbHost in [b"x", b"skylined.nl", b"1.a-z.domain", b"0.1.2.3", b"[0:1:2:3:4:5:6:7]"]:
      assert sbHost == "" or grbHostInURL.match(sbHost), \
          "grbHostInURL does not match %s" % repr(sbHost);
      for sbPath in [b"", b"/", b"/path", b"/path/with/sections"]:
        for sbQuery in [b"", b"?", b"?a", b"?a=1", b"?a=1&b=2", b"?a=1&a=2"]:
          for sbHash in [b"", b"#", b"#hash"]:
            sbURL = sbProtocol + b"://" + sbHost + sbPath + sbQuery + sbHash;
            oURL = cURL.foFromBytesString(sbURL);
