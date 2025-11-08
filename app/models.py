"""
Modelos de base de datos
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from datetime import datetime
from app.database import Base


class YapeTransaction(Base):
    """
    Modelo para almacenar las transacciones de Yape validadas
    """
    __tablename__ = "yape_transactions"

    id = Column(Integer, primary_key=True, index=True)

    # Datos del remitente
    sender_name = Column(String(255), nullable=True)
    sender_phone = Column(String(20), nullable=True)

    # Datos del destinatario
    receiver_name = Column(String(255), nullable=True)
    receiver_phone = Column(String(20), nullable=True)

    # Datos de la transacción
    amount = Column(Float, nullable=False)
    transaction_date = Column(String(50), nullable=True)  # Fecha de la transacción
    transaction_time = Column(String(50), nullable=True)  # Hora de la transacción

    # Código de seguridad/operación
    security_code = Column(String(100), nullable=True)
    operation_number = Column(String(100), nullable=True)

    # Metadata
    image_filename = Column(String(255), nullable=True)
    raw_analysis = Column(Text, nullable=True)  # Análisis completo de Gemini
    created_at = Column(DateTime, default=datetime.utcnow)

    # Estado de validación
    validation_status = Column(String(50), default="pending")  # pending, validated, rejected
    confidence_score = Column(Float, nullable=True)  # Score de confianza del análisis

    def __repr__(self):
        return f"<YapeTransaction(id={self.id}, amount={self.amount}, sender={self.sender_name})>"
