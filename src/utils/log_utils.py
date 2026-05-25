import logging
from typing import List


def get_last_n_lines(file_path: str, n: int) -> List[str]:
    """
    Récupère les n dernières lignes d'un fichier de logs.

    Args:
        file_path: Chemin vers le fichier de logs
        n: Nombre de lignes à récupérer

    Returns:
        Liste des n dernières lignes du fichier

    Raises:
        FileNotFoundError: Si le fichier n'existe pas
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            return lines[-n:] if n < len(lines) else lines
    except FileNotFoundError:
        logging.error(f"Fichier de logs introuvable : {file_path}")
        raise
    except Exception as e:
        logging.error(f"Erreur lors de la lecture des logs : {e}")
        raise
