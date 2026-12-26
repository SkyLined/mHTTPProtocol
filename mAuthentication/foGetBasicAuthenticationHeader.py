import base64;

from ..mHeadersTrailers import cHeader;

def foGetBasicAuthenticationHeader(sUsername: str, sPassword: str) -> cHeader:
  sbToken = base64.b64encode(f"{sUsername}:{sPassword}".encode("utf-8"));
  return cHeader(b"Authorization", b"Basic " + sbToken);
