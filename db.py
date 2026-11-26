import copy
from supabase import create_client

URL = "https://hzfqsliadkzekdpxtvnd.supabase.co"
KEY = "sb_publishable_sn6GdpLbig5pNpf-YqwPfg_9T2ATotO"
supabase = create_client(URL, KEY)


def login_utente(email: str, password: str):
    res = supabase.auth.sign_in_with_password({"email": email, "password": password})
    return res.user

def registra_utente(email: str, password: str):
    res = supabase.auth.sign_up({"email": email.strip().lower(), "password": password})
    if not res.user:
        raise ValueError("Impossibile completare la registrazione.")
    if not res.session:
        # Succede se l'email esiste già oppure se 'Confirm email' è ancora attivo su Supabase
        raise ValueError("Registrazione inviata: verifica che l'email non sia già registrata o conferma l'indirizzo.")
    return res.user

def get_barche_e_permessi(user_id: str):
    barche = supabase.table("barche").select("*").execute().data
    cond = supabase.table("condivisioni").select("barca_id, permesso").eq("utente_id", user_id).execute().data
    permessi = {row["barca_id"]: row["permesso"] for row in cond}
    return barche, permessi


def get_templates():
    return supabase.table("classi_template").select("id, nome_classe, dati_template").execute().data


def crea_nuova_barca(owner_id: str, template: dict, nome_barca: str, numero_velico: str):
    dati_iniziali = copy.deepcopy(template["dati_template"])
    nuova = {
        "owner_id": owner_id,
        "classe_id": template["id"],
        "nome_barca": nome_barca.strip(),
        "numero_velico": numero_velico.strip() if numero_velico else "",
        "dati_regolazioni": dati_iniziali,
    }
    res = supabase.table("barche").insert(nuova).execute()
    return res.data[0]

def elimina_barca(barca_id: str):
    """Elimina eventuali PDF nello Storage e poi cancella la barca (e tutto il resto a cascata)."""
    docs = get_documenti_barca(barca_id)
    paths = [d["storage_path"] for d in docs.values() if d.get("storage_path")]
    if paths:
        supabase.storage.from_("documenti_barche").remove(paths)

    supabase.table("barche").delete().eq("id", barca_id).execute()

def aggiorna_regolazioni(barca_id: str, dati_regolazioni: dict):
    supabase.table("barche").update({"dati_regolazioni": dati_regolazioni}).eq("id", barca_id).execute()


def get_condivisioni_barca(barca_id: str):
    # Recupera le condivisioni attive associando l'email dalla tabella profili
    conds = supabase.table("condivisioni").select("id, utente_id, permesso").eq("barca_id", barca_id).execute().data
    risultato = []
    for c in conds:
        prof = supabase.table("profili").select("email").eq("id", c["utente_id"]).execute().data
        email = prof[0]["email"] if prof else "Utente sconosciuto"
        risultato.append({"id": c["id"], "utente_id": c["utente_id"], "email": email, "permesso": c["permesso"]})
    return risultato


def condividi_barca_con_email(barca_id: str, email_invitato: str, permesso: str):
    # Cerca l'utente tramite email
    prof = supabase.table("profili").select("id").eq("email", email_invitato.strip().lower()).execute().data
    if not prof:
        raise ValueError("Nessun utente registrato trovato con questa email.")
    
    utente_id = prof[0]["id"]
    record = {
        "barca_id": barca_id,
        "utente_id": utente_id,
        "permesso": permesso,
    }
    supabase.table("condivisioni").upsert(record, on_conflict="barca_id,utente_id").execute()


def rimuovi_condivisione(condivisione_id: str):
    supabase.table("condivisioni").delete().eq("id", condivisione_id).execute()

# ==============================================================================
# GESTIONE BASELINE TENSIONI
# ==============================================================================

def get_baseline_barca(barca_id: str):
    return (
        supabase.table("baseline_tensioni")
        .select("*")
        .eq("barca_id", barca_id)
        .order("created_at")
        .execute()
        .data
    )


def aggiungi_baseline(barca_id: str, dati_baseline: dict):
    record = {"barca_id": barca_id, **dati_baseline}
    return supabase.table("baseline_tensioni").insert(record).execute().data[0]


def aggiorna_baseline(baseline_id: str, dati_baseline: dict):
    supabase.table("baseline_tensioni").update(dati_baseline).eq("id", baseline_id).execute()


def elimina_baseline(baseline_id: str):
    supabase.table("baseline_tensioni").delete().eq("id", baseline_id).execute()


# ==============================================================================
# GESTIONE INVENTARIO VELE
# ==============================================================================

def get_inventario_vele(barca_id: str):
    return (
        supabase.table("inventario_vele")
        .select("*")
        .eq("barca_id", barca_id)
        .order("categoria")
        .order("nome_vela")
        .execute()
        .data
    )


def aggiungi_vela(barca_id: str, dati_vela: dict):
    record = {"barca_id": barca_id, **dati_vela}
    return supabase.table("inventario_vele").insert(record).execute().data[0]


def elimina_vela(vela_id: str):
    supabase.table("inventario_vele").delete().eq("id", vela_id).execute()


# ==============================================================================
# GESTIONE LOG TENSIONI (DIARIO USCITE)
# ==============================================================================

def get_log_tensioni(barca_id: str):
    return (
        supabase.table("log_tensioni")
        .select(
            "*, "
            "randa:inventario_vele!randa_id(id, nome_vela), "
            "fiocco_genoa:inventario_vele!fiocco_genoa_id(id, nome_vela), "
            "vela_prua:inventario_vele!vela_prua_id(id, nome_vela)"
        )
        .eq("barca_id", barca_id)
        .order("data", desc=True)
        .execute()
        .data
    )


def aggiungi_log_tensione(barca_id: str, dati_log: dict):
    record = {"barca_id": barca_id, **dati_log}
    return supabase.table("log_tensioni").insert(record).execute().data[0]


def elimina_log_tensione(log_id: str):
    supabase.table("log_tensioni").delete().eq("id", log_id).execute()

# ==============================================================================
# GESTIONE DOCUMENTI PDF (CERTIFICATO DI STAZZA & ASSICURAZIONE)
# ==============================================================================

def get_documenti_barca(barca_id: str) -> dict:
    """Restituisce un dizionario indicizzato per tipo ('stazza', 'assicurazione')."""
    righe = (
        supabase.table("documenti_barca")
        .select("*")
        .eq("barca_id", barca_id)
        .execute()
        .data
    )
    return {r["tipo"]: r for r in righe}


def carica_documento_pdf(barca_id: str, tipo: str, nome_file: str, file_bytes: bytes):
    """Carica (o sovrascrive) un PDF nello Storage e salva i metadati su DB."""
    if tipo not in ("stazza", "assicurazione"):
        raise ValueError("Tipo documento non valido.")

    storage_path = f"{barca_id}/{tipo}.pdf"

    # 1. Caricamento nel bucket privato con sovrascrittura se già presente
    supabase.storage.from_("documenti_barche").upload(
        path=storage_path,
        file=file_bytes,
        file_options={
            "content-type": "application/pdf",
            "upsert": "true",
        },
    )

    # 2. Salvataggio/aggiornamento metadati nella tabella relazionale
    record = {
        "barca_id": barca_id,
        "tipo": tipo,
        "nome_file": nome_file,
        "storage_path": storage_path,
    }
    res = (
        supabase.table("documenti_barca")
        .upsert(record, on_conflict="barca_id,tipo")
        .execute()
    )
    return res.data[0]


def get_url_download_documento(storage_path: str, scadenza_secondi: int = 3600) -> str:
    """Genera un URL firmato temporaneo per aprire o scaricare il PDF."""
    res = supabase.storage.from_("documenti_barche").create_signed_url(
        storage_path, scadenza_secondi
    )
    return res["signedURL"]


def elimina_documento_pdf(doc_id: str, storage_path: str):
    """Elimina il file dallo Storage e rimuove il record dal database."""
    supabase.storage.from_("documenti_barche").remove([storage_path])
    supabase.table("documenti_barca").delete().eq("id", doc_id).execute()