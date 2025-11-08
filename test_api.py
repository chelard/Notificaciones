"""
Script de prueba para la API de Yape Receipt Validator
"""
import requests
import json
import sys
from pathlib import Path


class APITester:
    """Clase para probar la API"""

    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def test_health(self):
        """Prueba el endpoint de health check"""
        print("\n" + "="*60)
        print("1. Probando Health Check...")
        print("="*60)

        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                print("✓ Health check exitoso")
                print(f"  Status: {data.get('status')}")
                print(f"  Timestamp: {data.get('timestamp')}")
                return True
            else:
                print(f"✗ Error: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"✗ Error de conexión: {e}")
            print("\nAsegúrate de que el servidor está ejecutándose:")
            print("  python run.py")
            return False

    def test_root(self):
        """Prueba el endpoint raíz"""
        print("\n" + "="*60)
        print("2. Probando Endpoint Raíz...")
        print("="*60)

        try:
            response = requests.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                print("✓ Endpoint raíz exitoso")
                print(f"  Message: {data.get('message')}")
                print(f"  Version: {data.get('version')}")
                return True
            else:
                print(f"✗ Error: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"✗ Error: {e}")
            return False

    def test_stats(self):
        """Prueba el endpoint de estadísticas"""
        print("\n" + "="*60)
        print("3. Probando Estadísticas...")
        print("="*60)

        try:
            response = requests.get(f"{self.base_url}/api/v1/stats")
            if response.status_code == 200:
                data = response.json()
                print("✓ Estadísticas obtenidas")
                print(f"  Total de transacciones: {data.get('total_transactions')}")
                print(f"  Transacciones validadas: {data.get('validated_transactions')}")
                print(f"  Transacciones pendientes: {data.get('pending_transactions')}")
                print(f"  Monto total: S/ {data.get('total_amount', 0):.2f}")
                print(f"  Monto promedio: S/ {data.get('average_amount', 0):.2f}")
                return True
            else:
                print(f"✗ Error: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"✗ Error: {e}")
            return False

    def test_get_transactions(self):
        """Prueba el endpoint de obtener transacciones"""
        print("\n" + "="*60)
        print("4. Probando Listado de Transacciones...")
        print("="*60)

        try:
            response = requests.get(f"{self.base_url}/api/v1/transactions")
            if response.status_code == 200:
                transactions = response.json()
                print(f"✓ Transacciones obtenidas: {len(transactions)}")
                if transactions:
                    print("\nÚltimas transacciones:")
                    for i, trans in enumerate(transactions[:3], 1):
                        print(f"\n  Transacción {i}:")
                        print(f"    ID: {trans.get('id')}")
                        print(f"    Monto: S/ {trans.get('amount', 0):.2f}")
                        print(f"    Estado: {trans.get('validation_status')}")
                        print(f"    Remitente: {trans.get('sender_name', 'N/A')}")
                        print(f"    Destinatario: {trans.get('receiver_name', 'N/A')}")
                return True
            else:
                print(f"✗ Error: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"✗ Error: {e}")
            return False

    def test_upload_image(self, image_path=None):
        """Prueba el endpoint de subir imagen"""
        print("\n" + "="*60)
        print("5. Probando Subida de Imagen...")
        print("="*60)

        if not image_path:
            print("ℹ Omitiendo prueba de subida (no se proporcionó imagen)")
            print("  Para probar con una imagen:")
            print("  python test_api.py ruta/a/imagen.jpg")
            return None

        if not Path(image_path).exists():
            print(f"✗ La imagen no existe: {image_path}")
            return False

        print(f"  Subiendo imagen: {image_path}")

        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{self.base_url}/api/v1/upload",
                    files=files
                )

            if response.status_code == 200:
                data = response.json()
                print("✓ Imagen procesada exitosamente")
                print(f"\n  Transaction ID: {data.get('transaction_id')}")

                if 'analysis' in data:
                    analysis = data['analysis']
                    print("\n  Análisis:")
                    print(f"    Remitente: {analysis.get('sender_name', 'N/A')}")
                    print(f"    Tel. Remitente: {analysis.get('sender_phone', 'N/A')}")
                    print(f"    Destinatario: {analysis.get('receiver_name', 'N/A')}")
                    print(f"    Tel. Destinatario: {analysis.get('receiver_phone', 'N/A')}")
                    print(f"    Monto: S/ {analysis.get('amount', 0):.2f}")
                    print(f"    Fecha: {analysis.get('transaction_date', 'N/A')}")
                    print(f"    Hora: {analysis.get('transaction_time', 'N/A')}")
                    print(f"    Código Seg.: {analysis.get('security_code', 'N/A')}")
                    print(f"    Num. Operación: {analysis.get('operation_number', 'N/A')}")
                    print(f"    Confianza: {analysis.get('confidence_score', 0)*100:.1f}%")

                return True
            else:
                print(f"✗ Error: {response.status_code}")
                print(f"  Detalle: {response.text}")
                return False

        except requests.exceptions.RequestException as e:
            print(f"✗ Error: {e}")
            return False

    def run_all_tests(self, image_path=None):
        """Ejecuta todas las pruebas"""
        print("\n" + "="*60)
        print("PRUEBAS DE API - YAPE RECEIPT VALIDATOR")
        print("="*60)

        results = []

        # Pruebas básicas
        results.append(("Health Check", self.test_health()))
        results.append(("Endpoint Raíz", self.test_root()))
        results.append(("Estadísticas", self.test_stats()))
        results.append(("Listar Transacciones", self.test_get_transactions()))

        # Prueba de subida de imagen (opcional)
        upload_result = self.test_upload_image(image_path)
        if upload_result is not None:
            results.append(("Subir Imagen", upload_result))

        # Resumen
        print("\n" + "="*60)
        print("RESUMEN DE PRUEBAS")
        print("="*60)

        passed = sum(1 for _, result in results if result)
        total = len(results)

        for test_name, result in results:
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"  {status} - {test_name}")

        print("\n" + "="*60)
        print(f"Resultado: {passed}/{total} pruebas exitosas")
        print("="*60)

        return passed == total


def main():
    """Función principal"""
    image_path = sys.argv[1] if len(sys.argv) > 1 else None

    print("\nYape Receipt Validator API - Test Suite")
    print(f"URL Base: http://localhost:8000")

    if image_path:
        print(f"Imagen de prueba: {image_path}")

    tester = APITester()
    success = tester.run_all_tests(image_path)

    if success:
        print("\n✓ Todas las pruebas pasaron exitosamente")
        sys.exit(0)
    else:
        print("\n✗ Algunas pruebas fallaron")
        sys.exit(1)


if __name__ == "__main__":
    main()
