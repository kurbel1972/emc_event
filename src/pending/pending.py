# src/pending/pending.py
from db.connection import get_collection
from db.sqlserver_utils import get_data_evento_c, get_data_ndga


def process_pending_records():
    """
    Finds records with data_evento_emc and data_ndga null, tries to fill via SQL Server.
    """
    collection = get_collection()
    pending = collection.find({"data_evento_emc": None, "data_ndga": None})
    for doc in pending:
        numero_cpa = doc.get("numero_cpa")
        if not numero_cpa:
            continue
        data_evento_emc = get_data_evento_c(numero_cpa)
        if not data_evento_emc:
            continue
        data_ndga = get_data_ndga(numero_cpa)
        if not data_ndga:
            continue
        # Only update if both exist
        collection.update_one(
            {"_id": doc["_id"]},
            {"$set": {"data_evento_emc": data_evento_emc, "data_ndga": data_ndga}}
        )
        print(f"Updated MongoDB document _id={doc['_id']} with data_evento_emc and data_ndga.")
