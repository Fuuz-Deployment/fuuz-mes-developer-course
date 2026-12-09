# The course's Line 1 simulators (M1 and M2, and the M4 checkweigher) as one small image.
FROM python:3.12-slim
RUN pip install --no-cache-dir asyncua paho-mqtt
WORKDIR /sim
COPY line_sim.py checkweigher_sim.py ./
ENV PYTHONUNBUFFERED=1
CMD ["python", "line_sim.py", "--mqtt-host", "mqtt-broker"]
