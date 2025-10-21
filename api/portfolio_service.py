"""
Servicio de Portfolio Tracking
Proporciona funcionalidades para rastrear y analizar portfolios de criptomonedas
a través de múltiples exchanges.
"""

import ccxt
from typing import Dict, List, Optional
from datetime import datetime
from bbdd import session, ApiCredential
from sqlalchemy.exc import SQLAlchemyError


class PortfolioService:
    """
    Servicio principal para gestionar portfolios de criptomonedas.
    """

    def __init__(self, user_id: int):
        """
        Inicializa el servicio de portfolio para un usuario específico.

        Args:
            user_id: ID del usuario
        """
        self.user_id = user_id
        self.exchange_instances = {}

    def load_user_exchanges(self) -> Dict[str, any]:
        """
        Carga todas las conexiones de exchanges configuradas para el usuario.

        Returns:
            Diccionario con las instancias de exchanges conectados
        """
        try:
            # Obtener todas las credenciales del usuario
            credentials = session.query(ApiCredential).filter_by(
                user_id=self.user_id
            ).all()

            for cred in credentials:
                try:
                    # Obtener credenciales desencriptadas
                    decrypted = cred.get_credentials()

                    # Crear instancia del exchange
                    exchange_class = getattr(ccxt, cred.exchange.lower())

                    if decrypted['api_password']:
                        exchange_instance = exchange_class({
                            'apiKey': decrypted['api_key'],
                            'secret': decrypted['api_secret'],
                            'password': decrypted['api_password'],
                            'enableRateLimit': True,
                        })
                    else:
                        exchange_instance = exchange_class({
                            'apiKey': decrypted['api_key'],
                            'secret': decrypted['api_secret'],
                            'enableRateLimit': True,
                        })

                    self.exchange_instances[cred.exchange.lower()] = exchange_instance

                except Exception as e:
                    print(f"Error al conectar con {cred.exchange}: {str(e)}")
                    continue

            return self.exchange_instances

        except SQLAlchemyError as e:
            print(f"Error de base de datos: {str(e)}")
            return {}

    def get_total_balance(self) -> Dict[str, any]:
        """
        Obtiene el balance total consolidado de todos los exchanges.

        Returns:
            Diccionario con el balance total y desglose por exchange
        """
        if not self.exchange_instances:
            self.load_user_exchanges()

        total_balance = {}
        exchange_balances = {}

        for exchange_name, exchange in self.exchange_instances.items():
            try:
                balance = exchange.fetch_balance()

                # Guardar balance del exchange
                exchange_balances[exchange_name] = {
                    'total': balance.get('total', {}),
                    'free': balance.get('free', {}),
                    'used': balance.get('used', {})
                }

                # Consolidar en el balance total
                for currency, amount in balance.get('total', {}).items():
                    if amount > 0:
                        if currency not in total_balance:
                            total_balance[currency] = 0
                        total_balance[currency] += amount

            except Exception as e:
                print(f"Error al obtener balance de {exchange_name}: {str(e)}")
                exchange_balances[exchange_name] = {'error': str(e)}

        return {
            'total_balance': total_balance,
            'exchange_balances': exchange_balances,
            'timestamp': datetime.now().isoformat()
        }

    def get_portfolio_value_in_usd(self) -> Dict[str, any]:
        """
        Calcula el valor total del portfolio en USD.

        Returns:
            Diccionario con el valor total y desglose por moneda
        """
        balance_data = self.get_total_balance()
        total_balance = balance_data['total_balance']

        portfolio_value = {
            'total_usd': 0,
            'assets': {},
            'exchange_breakdown': {},
            'timestamp': datetime.now().isoformat()
        }

        # Usar el primer exchange disponible para obtener precios
        price_exchange = None
        for exchange_name, exchange in self.exchange_instances.items():
            price_exchange = exchange
            break

        if not price_exchange:
            return portfolio_value

        try:
            # Obtener precios de todas las monedas
            for currency, amount in total_balance.items():
                if currency == 'USD' or currency == 'USDT' or currency == 'USDC':
                    # Stablecoins cuentan como $1
                    usd_value = amount
                else:
                    try:
                        # Intentar obtener el precio en USDT
                        symbol = f"{currency}/USDT"
                        ticker = price_exchange.fetch_ticker(symbol)
                        price = ticker['last']
                        usd_value = amount * price
                    except:
                        try:
                            # Si falla, intentar con USD
                            symbol = f"{currency}/USD"
                            ticker = price_exchange.fetch_ticker(symbol)
                            price = ticker['last']
                            usd_value = amount * price
                        except:
                            # Si falla, marcar como no disponible
                            usd_value = 0
                            price = 0

                portfolio_value['assets'][currency] = {
                    'amount': amount,
                    'usd_value': usd_value,
                    'price': price if 'price' in locals() else 0,
                    'percentage': 0  # Se calculará después
                }

                portfolio_value['total_usd'] += usd_value

            # Calcular porcentajes
            for currency, asset_data in portfolio_value['assets'].items():
                if portfolio_value['total_usd'] > 0:
                    asset_data['percentage'] = (asset_data['usd_value'] / portfolio_value['total_usd']) * 100

            # Desglose por exchange
            for exchange_name, balance in balance_data['exchange_balances'].items():
                if 'error' not in balance:
                    exchange_value = 0
                    for currency, amount in balance.get('total', {}).items():
                        if currency in portfolio_value['assets']:
                            price = portfolio_value['assets'][currency]['price']
                            exchange_value += amount * price if price > 0 else amount if currency in ['USD', 'USDT', 'USDC'] else 0

                    portfolio_value['exchange_breakdown'][exchange_name] = {
                        'usd_value': exchange_value,
                        'percentage': (exchange_value / portfolio_value['total_usd'] * 100) if portfolio_value['total_usd'] > 0 else 0
                    }

        except Exception as e:
            print(f"Error al calcular valor del portfolio: {str(e)}")

        return portfolio_value

    def get_portfolio_summary(self) -> Dict[str, any]:
        """
        Obtiene un resumen completo del portfolio del usuario.

        Returns:
            Diccionario con toda la información del portfolio
        """
        portfolio_value = self.get_portfolio_value_in_usd()
        balance_data = self.get_total_balance()

        # Calcular estadísticas adicionales
        total_assets = len([a for a, d in portfolio_value['assets'].items() if d['amount'] > 0])
        connected_exchanges = len(self.exchange_instances)

        # Obtener top 5 activos por valor
        top_assets = sorted(
            portfolio_value['assets'].items(),
            key=lambda x: x[1]['usd_value'],
            reverse=True
        )[:5]

        return {
            'total_value_usd': portfolio_value['total_usd'],
            'total_assets': total_assets,
            'connected_exchanges': connected_exchanges,
            'assets': portfolio_value['assets'],
            'top_assets': [{'currency': k, **v} for k, v in top_assets],
            'exchange_breakdown': portfolio_value['exchange_breakdown'],
            'exchange_balances': balance_data['exchange_balances'],
            'timestamp': datetime.now().isoformat()
        }


def get_user_portfolio(user_id: int) -> Dict[str, any]:
    """
    Función helper para obtener el portfolio de un usuario.

    Args:
        user_id: ID del usuario

    Returns:
        Resumen completo del portfolio
    """
    service = PortfolioService(user_id)
    return service.get_portfolio_summary()
