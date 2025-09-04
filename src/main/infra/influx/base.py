# infra/influx/base.py
from datetime import datetime, timezone
import os
from typing import Final
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from config import INFLUXDB_URL, INFLUXDB_TOKEN, INFLUXDB_ORG, INFLUXDB_BUCKET
import logging

logger = logging.getLogger(__name__)

class InfluxBase:
    """
    *FastAPI 애플리케이션 전역*에서 공유하는 Influx 연결 싱글턴.
    """
    _instance = None
    _client = None
    _write_api = None
    _query_api = None
    _bucket = None
    _org = None

    @classmethod
    def init(cls):
        """Initialize InfluxDB client and APIs."""
        if cls._instance is None:
            try:
                cls._client = InfluxDBClient(
                    url=INFLUXDB_URL,
                    token=INFLUXDB_TOKEN,
                    org=INFLUXDB_ORG
                )
                cls._write_api = cls._client.write_api(write_options=SYNCHRONOUS)
                cls._query_api = cls._client.query_api()
                cls._bucket = INFLUXDB_BUCKET
                cls._org = INFLUXDB_ORG
                cls._instance = cls
                logger.info("InfluxDB client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize InfluxDB client: {str(e)}")
                raise

    @classmethod
    def close(cls):
        """Close InfluxDB client connection."""
        if cls._client is not None:
            try:
                cls._client.close()
                cls._instance = None
                cls._client = None
                cls._write_api = None
                cls._query_api = None
                logger.info("InfluxDB client closed successfully")
            except Exception as e:
                logger.error(f"Error closing InfluxDB client: {str(e)}")

    @classmethod
    def get_client(cls):
        """Get InfluxDB client instance."""
        if cls._instance is None:
            cls.init()
        return cls._client

    @classmethod
    def get_write_api(cls):
        """Get write API instance."""
        if cls._instance is None:
            cls.init()
        return cls._write_api

    @classmethod
    def get_query_api(cls):
        """Get query API instance."""
        if cls._instance is None:
            cls.init()
        return cls._query_api

    @classmethod
    def write_point(cls, point: Point):
        """Write a single point to InfluxDB."""
        if cls._instance is None:
            cls.init()
        try:
            cls._write_api.write(bucket=cls._bucket, org=cls._org, record=point)
            logger.debug(f"Successfully wrote point: {point}")
        except Exception as e:
            logger.error(f"Error writing point to InfluxDB: {str(e)}")
            raise

    @classmethod
    def write_points(cls, points: list[Point]):
        """Write multiple points to InfluxDB."""
        if cls._instance is None:
            cls.init()
        try:
            cls._write_api.write(bucket=cls._bucket, org=cls._org, record=points)
            logger.debug(f"Successfully wrote {len(points)} points")
        except Exception as e:
            logger.error(f"Error writing points to InfluxDB: {str(e)}")
            raise

    @classmethod
    def query(cls, query: str):
        """Execute a Flux query."""
        if cls._instance is None:
            cls.init()
        try:
            result = cls._query_api.query(query=query, org=cls._org)
            return result
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            raise
