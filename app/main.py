"""
API Principal de Yape Receipt Validator
"""
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime
from typing import List

from app.database import get_db, init_db
from app.models import YapeTransaction
from app.schemas import (
    YapeTransactionResponse,
    UploadResponse,
    AnalysisResult
)
from app.services.gemini_service import GeminiService

# Crear la aplicación FastAPI
app = FastAPI(
    title="Yape Receipt Validator API",
    description="API para validar y registrar operaciones de Yape mediante análisis de imágenes con Gemini 2.5",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crear directorio de uploads si no existe
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.on_event("startup")
async def startup_event():
    """
    Evento de inicio de la aplicación
    """
    print("Inicializando base de datos...")
    init_db()
    print("Base de datos inicializada correctamente")


@app.get("/")
async def root():
    """
    Endpoint raíz
    """
    return {
        "message": "Yape Receipt Validator API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "upload": "/api/v1/upload",
            "transactions": "/api/v1/transactions",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """
    Endpoint de health check
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/api/v1/upload", response_model=UploadResponse)
async def upload_receipt(
    file: UploadFile = File(..., description="Imagen de la constancia de Yape"),
    db: Session = Depends(get_db)
):
    """
    Sube y analiza una imagen de constancia de Yape

    Args:
        file: Archivo de imagen (JPG, PNG, etc.)
        db: Sesión de base de datos

    Returns:
        UploadResponse con el resultado del análisis y la transacción registrada
    """
    try:
        # Validar que sea una imagen
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail="El archivo debe ser una imagen (JPG, PNG, etc.)"
            )

        # Generar nombre único para el archivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = os.path.splitext(file.filename)[1]
        filename = f"yape_receipt_{timestamp}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, filename)

        # Guardar el archivo
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        print(f"Imagen guardada: {file_path}")

        # Analizar la imagen con Gemini
        gemini_service = GeminiService()
        analysis_result = gemini_service.analyze_yape_receipt(file_path)

        print(f"Análisis completado: {analysis_result}")

        # Determinar el estado de validación basado en el confidence score
        validation_status = "validated" if (
            analysis_result.confidence_score and
            analysis_result.confidence_score >= 0.6
        ) else "pending"

        # Crear el registro en la base de datos
        transaction = YapeTransaction(
            sender_name=analysis_result.sender_name,
            sender_phone=analysis_result.sender_phone,
            receiver_name=analysis_result.receiver_name,
            receiver_phone=analysis_result.receiver_phone,
            amount=analysis_result.amount or 0.0,
            transaction_date=analysis_result.transaction_date,
            transaction_time=analysis_result.transaction_time,
            security_code=analysis_result.security_code,
            operation_number=analysis_result.operation_number,
            image_filename=filename,
            raw_analysis=analysis_result.raw_text,
            validation_status=validation_status,
            confidence_score=analysis_result.confidence_score
        )

        db.add(transaction)
        db.commit()
        db.refresh(transaction)

        print(f"Transacción registrada con ID: {transaction.id}")

        return UploadResponse(
            success=True,
            message="Imagen procesada correctamente",
            transaction_id=transaction.id,
            analysis=analysis_result,
            transaction=YapeTransactionResponse.from_orm(transaction)
        )

    except Exception as e:
        print(f"Error al procesar imagen: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar la imagen: {str(e)}"
        )


@app.get("/api/v1/transactions", response_model=List[YapeTransactionResponse])
async def get_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtiene la lista de transacciones registradas

    Args:
        skip: Número de registros a saltar
        limit: Número máximo de registros a retornar
        db: Sesión de base de datos

    Returns:
        Lista de transacciones
    """
    transactions = db.query(YapeTransaction)\
        .order_by(YapeTransaction.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()

    return transactions


@app.get("/api/v1/transactions/{transaction_id}", response_model=YapeTransactionResponse)
async def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtiene una transacción específica por ID

    Args:
        transaction_id: ID de la transacción
        db: Sesión de base de datos

    Returns:
        Transacción encontrada
    """
    transaction = db.query(YapeTransaction)\
        .filter(YapeTransaction.id == transaction_id)\
        .first()

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transacción con ID {transaction_id} no encontrada"
        )

    return transaction


@app.delete("/api/v1/transactions/{transaction_id}")
async def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    """
    Elimina una transacción

    Args:
        transaction_id: ID de la transacción a eliminar
        db: Sesión de base de datos

    Returns:
        Mensaje de confirmación
    """
    transaction = db.query(YapeTransaction)\
        .filter(YapeTransaction.id == transaction_id)\
        .first()

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transacción con ID {transaction_id} no encontrada"
        )

    # Eliminar archivo de imagen si existe
    if transaction.image_filename:
        image_path = os.path.join(UPLOAD_DIR, transaction.image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)

    db.delete(transaction)
    db.commit()

    return {
        "success": True,
        "message": f"Transacción {transaction_id} eliminada correctamente"
    }


@app.get("/api/v1/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """
    Obtiene estadísticas de las transacciones

    Args:
        db: Sesión de base de datos

    Returns:
        Estadísticas generales
    """
    total_transactions = db.query(YapeTransaction).count()
    validated_transactions = db.query(YapeTransaction)\
        .filter(YapeTransaction.validation_status == "validated")\
        .count()
    pending_transactions = db.query(YapeTransaction)\
        .filter(YapeTransaction.validation_status == "pending")\
        .count()

    total_amount = db.query(YapeTransaction).all()
    total_sum = sum([t.amount for t in total_amount])

    return {
        "total_transactions": total_transactions,
        "validated_transactions": validated_transactions,
        "pending_transactions": pending_transactions,
        "total_amount": total_sum,
        "average_amount": total_sum / total_transactions if total_transactions > 0 else 0
    }
