# GENERATE DI 
```bash
openssl req -x509 -newkey rsa:2048 -noenc -keyout dimok.key -out Di.crt -days 30 \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,DNS:DI,IP:127.0.0.1" \
  -addext "basicConstraints=critical,CA:FALSE"
```
