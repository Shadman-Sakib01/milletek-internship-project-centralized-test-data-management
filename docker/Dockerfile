FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=5000
ENV MONGODB_URI=mongodb://mongodb:27017/test_data_mgmt

EXPOSE 5000

CMD ["python", "-m", "app.main"]
