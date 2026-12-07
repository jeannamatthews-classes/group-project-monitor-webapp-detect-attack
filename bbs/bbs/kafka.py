import logging
from kafka import KafkaProducer, JsonSerializer
import os

TOPIC = 'messages'

BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

logger = logging.getLogger(__name__)

producer = KafkaProducer(bootstrap_servers=BOOTSTRAP_SERVERS, value_serializer = JsonSerializer())

def send_post(user: str, body: str):
    message = {
        "user": user,
        "body": body
    }

    producer.send(TOPIC, message)
    producer.flush()

    logger.info(f"Sent '{message}' to Kafka")
