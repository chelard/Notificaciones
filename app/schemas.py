"""
Schemas de Pydantic para validación de datos
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class YapeTransactionBase(BaseModel):
    """Schema base para transacciones de Yape"""
    sender_name: Optional[str] = None
    sender_phone: Optional[str] = None
    receiver_name: Optional[str] = None
    receiver_phone: Optional[str] = None
    amount: float
    transaction_date: Optional[str] = None
    transaction_time: Optional[str] = None
    security_code: Optional[str] = None
    operation_number: Optional[str] = None


class YapeTransactionCreate(YapeTransactionBase):
    """Schema para crear una transacción"""
    image_filename: Optional[str] = None
    raw_analysis: Optional[str] = None
    validation_status: str = "pending"
    confidence_score: Optional[float] = None


class YapeTransactionResponse(YapeTransactionBase):
    """Schema para respuesta de transacción"""
    id: int
    image_filename: Optional[str] = None
    validation_status: str
    confidence_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisResult(BaseModel):
    """Schema para el resultado del análisis de Gemini"""
    sender_name: Optional[str] = Field(None, description="Nombre del remitente")
    sender_phone: Optional[str] = Field(None, description="Teléfono del remitente")
    receiver_name: Optional[str] = Field(None, description="Nombre del destinatario")
    receiver_phone: Optional[str] = Field(None, description="Teléfono del destinatario")
    amount: Optional[float] = Field(None, description="Monto de la transacción")
    transaction_date: Optional[str] = Field(None, description="Fecha de la transacción")
    transaction_time: Optional[str] = Field(None, description="Hora de la transacción")
    security_code: Optional[str] = Field(None, description="Código de seguridad")
    operation_number: Optional[str] = Field(None, description="Número de operación")
    confidence_score: Optional[float] = Field(None, description="Score de confianza (0-1)")
    raw_text: Optional[str] = Field(None, description="Texto completo del análisis")


class UploadResponse(BaseModel):
    """Schema para respuesta de carga de imagen"""
    success: bool
    message: str
    transaction_id: Optional[int] = None
    analysis: Optional[AnalysisResult] = None
    transaction: Optional[YapeTransactionResponse] = None
