from mHTTPProtocol import cResponse, cHeader, cHeaders;

def fTestResponse(bRunFullTests):
  oHeaders = cHeaders();
  oAddedHeader = oHeaders.foReplaceOrAddUniqueNameAndValue(b"X-Test", b"first");
  assert oHeaders.faoGet() == [oAddedHeader];
  assert oAddedHeader.sbName == b"X-Test" and oAddedHeader.sbValue == b"first";
  oOtherHeader = oHeaders.foAddNameAndValue(b"Other", b"unchanged");
  oReplacementHeader = oHeaders.foReplaceOrAddUniqueNameAndValue(b"x-test", b"first");
  assert oReplacementHeader is not oAddedHeader;
  assert oHeaders.faoGet() == [oOtherHeader, oReplacementHeader];
  assert oReplacementHeader.sbName == b"x-test" and oReplacementHeader.sbValue == b"first";
  oHeaders.foAddNameAndValue(b"x-test", b"first");
  oAnotherHeader = oHeaders.foAddNameAndValue(b"Another", b"also unchanged");
  oHeaders.foAddNameAndValue(b"X-TEST", b"different");
  oUpdatedHeader = oHeaders.foReplaceOrAddUniqueNameAndValue(b"X-Test", b"updated");
  assert oUpdatedHeader is not oReplacementHeader;
  assert oHeaders.faoGet() == [oOtherHeader, oAnotherHeader, oUpdatedHeader];
  assert oUpdatedHeader.sbName == b"X-Test" and oUpdatedHeader.sbValue == b"updated";

  oResponse = cResponse(
    o0zHeaders = cHeaders([
      cHeader(b"content-length", b"100"),
      cHeader(b"CONTENT-LENGTH", b"200"),
      cHeader(b"X-Test", b"unchanged"),
    ]),
    sbBody = b"initial",
    bSetContentLengthHeader = True,
  );
  assert [oHeader.sbValue for oHeader in oResponse.oHeaders.faoGetForNormalizedName(b"Content-Length")] == [b"7"];
  for sbBody in [b"initial", b"a longer body", b""]:
    oResponse.fSetBody(sbBody, bSetContentLengthHeader = True);
    aoContentLengthHeaders = oResponse.oHeaders.faoGetForNormalizedName(b"Content-Length");
    assert len(aoContentLengthHeaders) == 1;
    assert aoContentLengthHeaders[0].sbValue == b"%d" % len(sbBody);
    assert oResponse.oHeaders.fu0GetContentLength() == len(sbBody);
    assert oResponse.fsbSerialize().endswith(b"\r\n\r\n" + sbBody);
  assert oResponse.oHeaders.faoGetForNormalizedName(b"X-Test")[0].sbValue == b"unchanged";

  from mHTTPProtocol import cInvalidMessageException;

  for sResponseStartLine in [
    b"",     # empty
    b"HTTP/1.0",  # missing response code and status message
    b" 200",  # missing HTTP version and status message
    b"XYZ/1.0 200 Ok",  # Invalid protocol
    b"HTTP/1.0 XYZ Ok",  # Invalid response code
  ]:
    try:
      cResponse.fdxDeserializeStartLine(sResponseStartLine);
    except cInvalidMessageException:
      pass;
    else:
      raise AssertionError(f"Expected exception when parsing response start line: {sResponseStartLine}");

  sbResponse = b"HTTP/1.1 200 OK\r\n\r\n";
  sbProcessedResponse = cResponse.foDeserialize(sbResponse).fsbSerialize();
  assert sbProcessedResponse == sbResponse, \
      f"Expected response to survive serialization and deserialization unchanged.\nExpected: {sbResponse!a}\nActual: {sbProcessedResponse!a}";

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
