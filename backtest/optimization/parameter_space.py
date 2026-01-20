from typing import Dict, Any, List
import itertools


class ParameterSpace:
    """
    Define el espacio de parámetros para la optimización de una estrategia.
    """

    def __init__(self, strategy_class, static_params: Dict[str, Any], grid_params: Dict[str, List[Any]]):
        """
        Inicializa el espacio de parámetros.

        Args:
            strategy_class: La clase de la estrategia a optimizar.
            static_params (Dict[str, Any]): Parámetros fijos.
            grid_params (Dict[str, List[Any]]): Parámetros a combinar en el grid search.
        """
        self.strategy_class = strategy_class
        self.static_params = static_params
        self.grid_params = grid_params

    def get_combinations(self) -> List[Dict[str, Any]]:
        """
        Genera todas las combinaciones de parámetros del grid.

        Returns:
            List[Dict[str, Any]]: Una lista de diccionarios, donde cada uno es una
                                  combinación de parámetros para una ejecución.
        """
        if not self.grid_params:
            return [self.static_params]

        keys = self.grid_params.keys()
        values = self.grid_params.values()
        
        combinations = []
        for instance in itertools.product(*values):
            combo_dict = dict(zip(keys, instance))
            combo_dict.update(self.static_params)
            combinations.append(combo_dict)
            
        return combinations
