@echo off
echo ============================================
echo CREATING GOST SIGNATURE - COMPLETE PROCESS
echo ============================================

echo.
echo Step 1: Creating GOST private key...
docker run --rm -v "%cd%:/work" rnix/openssl-gost sh -c "openssl genpkey -algorithm gost2012_256 -pkeyopt paramset:A -out /work/out/real_privkey.pem && echo 'Private key created' && ls -la /work/out/real_privkey.pem"

echo.
echo Step 2: Creating self-signed certificate...
docker run --rm -v "%cd%:/work" rnix/openssl-gost sh -c "openssl req -new -x509 -key /work/out/real_privkey.pem -out /work/out/self_signed_cert.pem -days 365 -subj '/CN=Test GOST Certificate/O=Test/C=RU' && echo 'Certificate created' && ls -la /work/out/self_signed_cert.pem"

echo.
echo Step 3: Creating GOST signature...
docker run --rm -v "%cd%:/work" rnix/openssl-gost sh -c "openssl smime -sign -signer /work/out/self_signed_cert.pem -inkey /work/out/real_privkey.pem -in /work/doc.pdf -binary -nodetach -outform DER -out /work/out/new_signature.sig && echo 'Signature created' && ls -la /work/out/new_signature.sig"

echo.
echo Step 4: Verifying signature...
docker run --rm -v "%cd%:/work" rnix/openssl-gost sh -c "openssl smime -verify -in /work/out/new_signature.sig -certfile /work/out/self_signed_cert.pem -CAfile /work/out/self_signed_cert.pem -inform der -out /work/out/extracted_document.pdf && echo 'VERIFICATION: SUCCESS' && ls -la /work/out/extracted_document.pdf || echo 'VERIFICATION: FAILED'"

echo.
echo ============================================
echo FINAL RESULTS
echo ============================================
if exist out\real_privkey.pem echo ✓ Private key: out\real_privkey.pem
if exist out\self_signed_cert.pem echo ✓ Certificate: out\self_signed_cert.pem  
if exist out\new_signature.sig echo ✓ Signature: out\new_signature.sig
if exist out\extracted_document.pdf echo ✓ Extracted document: out\extracted_document.pdf

echo.
echo GOST signature creation complete!