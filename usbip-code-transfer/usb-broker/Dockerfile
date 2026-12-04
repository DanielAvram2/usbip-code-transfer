FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libusb-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY usb_broker.py .

EXPOSE 8080

CMD ["python", "usb_broker.py"]