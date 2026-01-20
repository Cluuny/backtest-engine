class Position:
    """
    Representa una posición abierta en un activo.
    """

    def __init__(self, symbol: str, size: float, entry_price: float):
        """
        Inicializa una posición.

        Args:
            symbol (str): El símbolo del activo.
            size (float): La cantidad del activo.
            entry_price (float): El precio de entrada.
        """
        self.symbol = symbol
        self.size = size
        self.entry_price = entry_price
        self.current_value = size * entry_price

    def update_value(self, current_price: float):
        """
        Actualiza el valor de mercado de la posición.
        """
        self.current_value = self.size * current_price

    def __repr__(self):
        return f"Position(symbol={self.symbol}, size={self.size}, entry_price={self.entry_price}, current_value={self.current_value:.2f})"
