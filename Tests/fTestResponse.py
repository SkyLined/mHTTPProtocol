from mHTTPProtocol import cResponse, cHeader, cHeaders;

def fTestResponse(bRunFullTests):
  oResponseWithoutHeaders = cResponse(o0zHeaders = None);
  assert oResponseWithoutHeaders.oHeaders.faoGet() == [];
  assert cResponse().oHeaders.faoGet();
  try:
    cResponse(o0zHeaders = []);
  except AssertionError:
    pass;
  else:
    raise AssertionError("Expected an exception for invalid headers.");

  from mHTTPProtocol import (
    cInvalidCharsetValueException, cMissingCharsetValueException, cUnhandledCharsetValueException,
    cDataCannotBeDecodedWithCharsetException, cDataCannotBeEncodedWithCharsetException,
    fsCharacterDecodeDataUsingCharsetValue, fsbCharacterEncodeDataUsingCharsetValue,
  );

  assert fsCharacterDecodeDataUsingCharsetValue(sbData = b"\xff", sb0Charset = None) == "\u00ff";
  assert fsbCharacterEncodeDataUsingCharsetValue(sData = "caf\u00e9", sb0Charset = b"utf-8") == b"caf\xc3\xa9";
  for sbData, sbCharset, cExpectedException in [
    (b"data", b"\xff", cInvalidCharsetValueException),
    (b"data", b"not-a-real-charset", cUnhandledCharsetValueException),
    (b"\xff", b"utf-8", cDataCannotBeDecodedWithCharsetException),
  ]:
    try:
      fsCharacterDecodeDataUsingCharsetValue(sbData = sbData, sb0Charset = sbCharset);
    except cExpectedException:
      pass;
    else:
      raise AssertionError("Expected %s for charset %r" % (cExpectedException.__name__, sbCharset));
  for sData, sbCharset, cExpectedException in [
    ("data", b"\xff", cInvalidCharsetValueException),
    ("data", b"not-a-real-charset", cUnhandledCharsetValueException),
    ("\u00e9", b"ascii", cDataCannotBeEncodedWithCharsetException),
  ]:
    try:
      fsbCharacterEncodeDataUsingCharsetValue(sData = sData, sb0Charset = sbCharset);
    except cExpectedException:
      pass;
    else:
      raise AssertionError("Expected %s for charset %r" % (cExpectedException.__name__, sbCharset));
  try:
    fsbCharacterEncodeDataUsingCharsetValue(sData = "\u0100", sb0Charset = None);
  except cMissingCharsetValueException as oException:
    assert oException.sData == "\u0100" and oException.sb0Charset is None;
  else:
    raise AssertionError("Expected an exception when encoding without a charset");

  
  for oRequest in [
    cResponse(
      sbzVersion = b"HTTP/1.0",
      uzStatusCode = 200,
      sbzReasonPhrase = b"OK",
      o0zHeaders = cHeaders(),
      sbBody = b"Body",
    ),
    cResponse(
      sbzVersion = b"HTTP/1.0",
      uzStatusCode = 404,
      sbzReasonPhrase = b"Not Found",
      o0zHeaders = cHeaders(),
      sbBody = b"Body",
      bSetContentLengthHeader = True,
    ),
    cResponse(
      sbzVersion = b"HTTP/1.1",
      uzStatusCode = 500,
      sbzReasonPhrase = b"Internal server error",
      sbBody = b"Body",
    ),
  ]:
    sbRequest = oRequest.fsbSerialize();
    oClone = oRequest.foClone();
    sbClone = oClone.fsbSerialize()
    assert sbRequest == sbClone, \
        sbRequest + sbClone;
