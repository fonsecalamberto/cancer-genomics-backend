FROM python:3.8 AS builder

WORKDIR /usr/src/app


@@ -9,13 +9,12 @@ RUN pip install --upgrade pip

COPY . .
RUN pip install --no-cache-dir .
RUN pip install -r requirements.txt

FROM python:3.8 AS test_runner

WORKDIR /tmp
COPY --from=builder /venv /venv
COPY --from=builder /usr/src/app/tests tests
COPY --from=builder /usr/src/app/.env.test /tmp/.env
ENV PATH=/venv/bin:$PATH

# install test dependencies

@@ -24,7 +23,8 @@ RUN pip install pytest
# run tests
RUN pytest tests

FROM python:3.8 AS service

WORKDIR /root/app/site-packages
COPY --from=test_runner /venv /venv
ENV PATH=/venv/bin:$PATH