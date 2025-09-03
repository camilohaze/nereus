"""
Paquete de sensores de Nereus.

Este paquete contiene utilidades para acceder a datos de sensórica.  Véase
`client.py` para una API asíncrona que proporciona la posición y el
rumbo actuales.
"""

from .client import subscribe_position  # noqa: F401
