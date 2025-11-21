# src/parsers/xml_parser.py
import os
from db.connection import numero_cpa_exists
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict, Any, Optional


def _parse_iso_date(date_str: Optional[str]) -> Optional[datetime]:
    """
    Parse an ISO-like date string (YYYY-MM-DD) to a datetime object.
    Returns None if parsing fails or string is empty.
    """
    if not date_str:
        return None

    try:
        # For dates like "2025-11-19"
        return datetime.fromisoformat(date_str)
    except ValueError:
        # Fallback / invalid format
        return None


def parse_xml_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse the given XML file and extract the important fields into a list of documents.
    One XML might contain multiple <Declaracao> nodes, so we return a list.

    Important fields (flattened):
        - data
        - numero_cpa
        - expedidor_codigo
        - expedidor_nome
        - expedidor_nif
        - expedidor_cod_pais
        - destinatario_cod_pais
        - data_evento_emc (derived from <Data> of <Declaracao> by default)

    The metadata fields (data_criacao, user_criacao, etc.) will be added elsewhere.
    """
    tree = ET.parse(file_path)
    root = tree.getroot()

    documents: List[Dict[str, Any]] = []

    # Expected structure:
    # <DeclaracoesExpToGIDWin>
    #   <Declaracao ...>
    #       <Data>...</Data>
    #       <NumeroCPA>...</NumeroCPA>
    #       <Expedidor>...</Expedidor>
    #       <Destinatario>...</Destinatario>
    #   </Declaracao>
    # </DeclaracoesExpToGIDWin>
    for declaracao in root.findall(".//Declaracao"):
        data_str = declaracao.findtext("Data")
        numero_cpa = declaracao.findtext("NumeroCPA")

        expedidor = declaracao.find("Expedidor")
        expedidor_codigo = expedidor.findtext("Codigo") if expedidor is not None else None
        expedidor_nome = expedidor.findtext("Nome") if expedidor is not None else None
        expedidor_nif = expedidor.findtext("NIF") if expedidor is not None else None
        expedidor_cod_pais = expedidor.findtext("CodPais") if expedidor is not None else None

        destinatario = declaracao.find("Destinatario")
        destinatario_cod_pais = (
            destinatario.findtext("CodPais") if destinatario is not None else None
        )

        # For now we assume data_evento_emc = <Data> of the declaration.
        data_evento_emc = None # _parse_iso_date(data_str)


        # Check for duplicate NumeroCPA before adding
        if numero_cpa and numero_cpa_exists(numero_cpa):
            print(f"NumeroCPA '{numero_cpa}' already exists in the database. Duplicate value not inserted.")
            continue

        doc: Dict[str, Any] = {
            "data": data_str,
            "numero_cpa": numero_cpa,
            "expedidor_codigo": expedidor_codigo,
            "expedidor_nome": expedidor_nome,
            "expedidor_nif": expedidor_nif,
            "expedidor_cod_pais": expedidor_cod_pais,
            "destinatario_cod_pais": destinatario_cod_pais,
            "data_evento_emc": data_evento_emc,
            "data_ndga": None,
            "source_file": os.path.basename(file_path),
        }

        documents.append(doc)

    return documents
