"""
Servicio de integración con Google Gemini 2.5 para análisis de imágenes de Yape
"""
import google.generativeai as genai
import os
import json
import re
from PIL import Image
from typing import Dict, Optional
from app.schemas import AnalysisResult


class GeminiService:
    """
    Servicio para analizar imágenes de constancias de Yape usando Gemini 2.5
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Inicializa el servicio de Gemini

        Args:
            api_key: API key de Google Gemini (si no se proporciona, se toma de variables de entorno)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY no configurado")

        genai.configure(api_key=self.api_key)

        # Configurar el modelo Gemini 2.5 Flash
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

    def analyze_yape_receipt(self, image_path: str) -> AnalysisResult:
        """
        Analiza una imagen de constancia de Yape y extrae los datos

        Args:
            image_path: Ruta de la imagen a analizar

        Returns:
            AnalysisResult con los datos extraídos
        """
        try:
            # Cargar la imagen
            image = Image.open(image_path)

            # Crear el prompt para Gemini
            prompt = """
Analiza esta imagen de una constancia de transferencia de Yape (billetera digital de Perú) y extrae la siguiente información en formato JSON:

{
  "sender_name": "nombre del remitente o persona que envía",
  "sender_phone": "teléfono del remitente (solo números)",
  "receiver_name": "nombre del destinatario o persona que recibe",
  "receiver_phone": "teléfono del destinatario (solo números)",
  "amount": monto de la transferencia (solo número, sin símbolos),
  "transaction_date": "fecha de la operación (formato DD/MM/YYYY o similar)",
  "transaction_time": "hora de la operación (formato HH:MM)",
  "security_code": "código de seguridad si existe",
  "operation_number": "número de operación o código único",
  "confidence_score": score de confianza de 0 a 1 sobre la calidad del análisis
}

IMPORTANTE:
- Extrae SOLO la información visible en la imagen
- Si un campo no está visible o no estás seguro, usa null
- El monto debe ser un número decimal sin símbolos de moneda
- Busca términos como "Enviaste", "Recibiste", "Yapeo", "Monto", "Fecha", "Hora", "Código"
- Asegúrate de que el JSON sea válido
- No incluyas texto adicional, solo el JSON

Responde ÚNICAMENTE con el objeto JSON, sin explicaciones adicionales.
"""

            # Generar respuesta con Gemini
            response = self.model.generate_content([prompt, image])

            # Extraer el texto de la respuesta
            raw_text = response.text.strip()

            # Intentar parsear el JSON de la respuesta
            analysis_data = self._parse_gemini_response(raw_text)

            # Agregar el texto crudo al resultado
            analysis_data['raw_text'] = raw_text

            # Crear el objeto AnalysisResult
            return AnalysisResult(**analysis_data)

        except Exception as e:
            print(f"Error al analizar imagen con Gemini: {str(e)}")
            # Retornar resultado vacío con error
            return AnalysisResult(
                confidence_score=0.0,
                raw_text=f"Error: {str(e)}"
            )

    def _parse_gemini_response(self, response_text: str) -> Dict:
        """
        Parsea la respuesta de Gemini y extrae el JSON

        Args:
            response_text: Texto de respuesta de Gemini

        Returns:
            Diccionario con los datos parseados
        """
        try:
            # Intentar extraer JSON del texto
            # Buscar bloques de código JSON
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_text = json_match.group(1)
            else:
                # Buscar cualquier objeto JSON en el texto
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    json_text = json_match.group(0)
                else:
                    json_text = response_text

            # Parsear el JSON
            data = json.loads(json_text)

            # Validar y limpiar los datos
            cleaned_data = {
                'sender_name': data.get('sender_name'),
                'sender_phone': self._clean_phone(data.get('sender_phone')),
                'receiver_name': data.get('receiver_name'),
                'receiver_phone': self._clean_phone(data.get('receiver_phone')),
                'amount': self._parse_amount(data.get('amount')),
                'transaction_date': data.get('transaction_date'),
                'transaction_time': data.get('transaction_time'),
                'security_code': data.get('security_code'),
                'operation_number': data.get('operation_number'),
                'confidence_score': data.get('confidence_score', 0.5)
            }

            return cleaned_data

        except json.JSONDecodeError as e:
            print(f"Error al parsear JSON: {str(e)}")
            print(f"Texto recibido: {response_text}")
            return {
                'confidence_score': 0.0,
                'amount': 0.0
            }

    def _clean_phone(self, phone: Optional[str]) -> Optional[str]:
        """
        Limpia el número de teléfono dejando solo dígitos

        Args:
            phone: Número de teléfono a limpiar

        Returns:
            Número de teléfono limpio o None
        """
        if not phone:
            return None

        # Remover todo excepto dígitos
        cleaned = re.sub(r'\D', '', str(phone))
        return cleaned if cleaned else None

    def _parse_amount(self, amount) -> float:
        """
        Parsea el monto a float

        Args:
            amount: Monto a parsear

        Returns:
            Monto como float
        """
        if amount is None:
            return 0.0

        try:
            # Si ya es un número
            if isinstance(amount, (int, float)):
                return float(amount)

            # Si es string, limpiar y convertir
            amount_str = str(amount).replace(',', '.').strip()
            # Remover símbolos de moneda
            amount_str = re.sub(r'[^\d.]', '', amount_str)
            return float(amount_str) if amount_str else 0.0

        except (ValueError, TypeError):
            return 0.0
