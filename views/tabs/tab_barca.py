import flet as ft
import db


def build_tab_barca(page: ft.Page, barca: dict, puo_modificare: bool, on_refresh=None, stato: dict = None):
    dati = barca.get("dati_regolazioni") or {}
    specs = dati.get("specifiche_fisse")
    dati_barca = dati.get("dati_barca", {})
    assetto = dati.get("assetto_banchina", dati.get("assetto_base_banchina", {}))

    # Se NON esistono "specifiche_fisse", allora è una barca di default / classe libera!
    is_default = not bool(specs)

    msg_barca = ft.Text("", color=ft.Colors.GREEN_700, weight=ft.FontWeight.BOLD)

    if is_default:
        # ==================================================================
        # BARCA DI DEFAULT / CLASSE LIBERA: NESSUNA SPECIFICA FISSA
        # Mostra e permette di modificare TUTTI i dati inseriti alla creazione
        # ==================================================================
        f_nome = ft.TextField(label="Nome Barca", value=str(barca.get("nome_barca", "")), width=220, dense=True, read_only=not puo_modificare)
        f_vela = ft.TextField(label="Numero Velico", value=str(barca.get("numero_velico", "")), width=140, dense=True, read_only=not puo_modificare)
        f_modello = ft.TextField(label="Modello Barca", value=str(dati_barca.get("modello_barca", "")), width=370, dense=True, read_only=not puo_modificare)

        f_cantiere = ft.TextField(label="Cantiere", value=str(dati_barca.get("cantiere", "")), width=220, dense=True, read_only=not puo_modificare)
        f_anno = ft.TextField(label="Anno costruzione", value=str(dati_barca.get("anno_costruzione") or ""), width=140, dense=True, keyboard_type=ft.KeyboardType.NUMBER, read_only=not puo_modificare)

        f_peso = ft.TextField(label="Peso (kg)", value=str(dati_barca.get("peso_kg") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.TEXT, read_only=not puo_modificare)
        f_peso_chiglia = ft.TextField(label="Peso in chiglia (kg)", value=str(dati_barca.get("peso_chiglia_kg") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.TEXT, read_only=not puo_modificare)

        f_lft = ft.TextField(label="Lunghezza LFT (mm)", value=str(dati_barca.get("lunghezza_lft_mm") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.TEXT, read_only=not puo_modificare)
        f_beam = ft.TextField(label="Larghezza Beam (mm)", value=str(dati_barca.get("larghezza_beam_mm") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.TEXT, read_only=not puo_modificare)
        f_pescaggio = ft.TextField(label="Pescaggio (mm)", value=str(dati_barca.get("pescaggio_mm") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.TEXT, read_only=not puo_modificare)
        f_max_p = ft.TextField(label="Max P (mm)", value=str(dati_barca.get("max_p_mm") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.TEXT, read_only=not puo_modificare)

        f_correttori = ft.TextField(label="Correttori di stazza", value=str(dati_barca.get("correttori_stazza", "")), width=370, dense=True, read_only=not puo_modificare)

        def parse_float(val):
            try:
                return float(val.replace(",", ".")) if val and val.strip() else None
            except ValueError:
                return None

        def parse_int(val):
            try:
                return int(float(val.replace(",", "."))) if val and val.strip() else None
            except ValueError:
                return None

        def salva_default(e):
            db.supabase.table("barche").update({
                "nome_barca": f_nome.value.strip() or barca["nome_barca"],
                "numero_velico": f_vela.value.strip(),
            }).eq("id", barca["id"]).execute()

            dati["dati_barca"] = {
                "modello_barca": f_modello.value.strip(),
                "cantiere": f_cantiere.value.strip(),
                "anno_costruzione": parse_int(f_anno.value),
                "peso_kg": parse_float(f_peso.value),
                "peso_chiglia_kg": parse_float(f_peso_chiglia.value),
                "lunghezza_lft_mm": parse_float(f_lft.value),
                "larghezza_beam_mm": parse_float(f_beam.value),
                "pescaggio_mm": parse_float(f_pescaggio.value),
                "max_p_mm": parse_float(f_max_p.value),
                "correttori_stazza": f_correttori.value.strip(),
            }
            db.aggiorna_regolazioni(barca["id"], dati)
            msg_barca.value = "✓ Dati barca salvati!"
            if on_refresh:
                on_refresh()
            else:
                page.update()

        page.add(
            ft.Text("Scheda Tecnica Barca", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800),
            #ft.Row([f_nome, f_vela], spacing=10),
            ft.Row([f_cantiere, f_anno], spacing=10),
            ft.Row([f_peso, f_peso_chiglia], spacing=10),
            ft.Row([f_correttori], spacing=10),
            ft.Row([f_lft, f_beam], spacing=10),
            ft.Row([f_pescaggio, f_max_p], spacing=10),
            
        )
        if puo_modificare:
            page.add(
                ft.Button("Salva Dati Barca", icon=ft.Icons.SAVE, bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE, width=370, on_click=salva_default),
                msg_barca,
            )

    else:
        # ==================================================================
        # CLASSE MONOTIPO CON TEMPLATE (es. METEOR)
        # ==================================================================
        peso_min = specs.get("dislocamento_minimo_kg", specs.get("dislocamento_kg", 770))
        page.add(
            ft.Text("Specifiche Fisse di Classe", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            f"LFT: {specs.get('lunghezza_ft_m', '-')}m  •  Larghezza: {specs.get('larghezza_max_m', '-')}m  •  Pescaggio: {specs.get('pescaggio_m', '-')}m",
                            size=12,
                        ),
                        ft.Text(
                            f"Peso min: {peso_min}kg  •  Randa: {specs.get('superficie_randa_mq', '-')}mq  •  Genoa: {specs.get('superficie_genoa_mq', '-')}mq  •  Fiocco: {specs.get('superficie_fiocco_mq', '-')}mq  •  Spi: {specs.get('superficie_spi_mq', '-')}mq",
                            size=12,
                        ),
                    ],
                    spacing=4,
                ),
                padding=10,
                bgcolor=ft.Colors.GREY_100,
                border_radius=8,
            ),
            ft.Text("Dati Specifici Scafo (Modificabili)", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800),
        )

        f_cantiere = ft.TextField(label="Cantiere", value=str(dati_barca.get("cantiere", "")), width=180, dense=True, read_only=not puo_modificare)
        f_anno = ft.TextField(label="Anno", value=str(dati_barca.get("anno_costruzione") or ""), width=180, dense=True, keyboard_type=ft.KeyboardType.NUMBER, read_only=not puo_modificare)
        f_peso = ft.TextField(label="Peso reale (kg)", value=str(dati_barca.get("peso_reale_kg", peso_min)), width=180, dense=True, keyboard_type=ft.KeyboardType.NUMBER, read_only=not puo_modificare)
        f_correttori = ft.TextField(label="Correttori (kg)", value=str(dati_barca.get("correttori_kg", "")), width=180, dense=True, read_only=not puo_modificare)
        f_albero = ft.TextField(label="Modello Albero", value=str(dati_barca.get("modello_albero", "")), width=180, dense=True, read_only=not puo_modificare)
        f_tensiometro = ft.TextField(label="Scala Tensiometro", value=str(dati_barca.get("scala_tensiometro", "Loos PT-1")), width=180, dense=True, read_only=not puo_modificare)

        f_strallo = ft.TextField(label="Lunghezza Strallo (mm)", value=str(assetto.get("lunghezza_strallo_mm", "")), width=118, dense=True, keyboard_type=ft.KeyboardType.NUMBER, read_only=not puo_modificare)
        f_rake = ft.TextField(label="Rake (mm)", value=str(assetto.get("rake_testa_albero_mm", "")), width=118, dense=True, keyboard_type=ft.KeyboardType.NUMBER, read_only=not puo_modificare)
        f_prebend = ft.TextField(label="Pre-bend (mm)", value=str(assetto.get("pre_bend_mm", "")), width=118, dense=True, keyboard_type=ft.KeyboardType.NUMBER, read_only=not puo_modificare)

        def salva_monotipo(e):
            dati["dati_barca"] = {
                "cantiere": f_cantiere.value.strip(),
                "anno_costruzione": int(f_anno.value) if f_anno.value.strip().isdigit() else None,
                "peso_reale_kg": float(f_peso.value.replace(",", ".")) if f_peso.value else peso_min,
                "correttori_kg": f_correttori.value.strip(),
                "modello_albero": f_albero.value.strip(),
                "scala_tensiometro": f_tensiometro.value.strip(),
            }
            dati["assetto_banchina"] = {
                "lunghezza_strallo_mm": int(f_strallo.value) if f_strallo.value.strip().isdigit() else None,
                "rake_testa_albero_mm": int(f_rake.value) if f_rake.value.strip().isdigit() else None,
                "pre_bend_mm": int(f_prebend.value) if f_prebend.value.strip().isdigit() else None,
            }
            db.aggiorna_regolazioni(barca["id"], dati)
            msg_barca.value = "✓ Dati barca salvati!"
            page.update()

        page.add(
            ft.Row([f_cantiere, f_anno], spacing=12, alignment=ft.MainAxisAlignment.START),
            ft.Row([f_peso, f_correttori], spacing=12, alignment=ft.MainAxisAlignment.START),
            ft.Row([f_albero, f_tensiometro], spacing=12, alignment=ft.MainAxisAlignment.START),
            ft.Text("Assetto Base Banchina", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800),
            ft.Row([f_strallo, f_rake, f_prebend], spacing=12, alignment=ft.MainAxisAlignment.START),
        )
        if puo_modificare:
            page.add(
                ft.Button("Salva Dati Barca", icon=ft.Icons.SAVE, bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE, width=370, on_click=salva_monotipo),
                msg_barca,
            )

# ==========================================================================
    # SEZIONE DOCUMENTI PDF (CERTIFICATO DI STAZZA & ASSICURAZIONE)
    # ==========================================================================
    page.add(
        ft.Divider(height=20),
        ft.Text("Documenti Barca (PDF)", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800),
    )

    docs = db.get_documenti_barca(barca["id"])
    msg_doc = ft.Text("", size=12, color=ft.Colors.RED_600)
    tipo_in_caricamento = {"valore": None}

    file_picker = stato.get("file_picker") if stato else None

    if file_picker:
        def on_pdf_selezionato(e: ft.FilePickerResultEvent):
            if not e.files or not tipo_in_caricamento["valore"]:
                return
            file_scelto = e.files[0]
            try:
                file_bytes = file_scelto.bytes
                if not file_bytes and file_scelto.path:
                    with open(file_scelto.path, "rb") as f:
                        file_bytes = f.read()

                if not file_bytes:
                    msg_doc.value = "Impossibile leggere il contenuto del PDF selezionato."
                    page.update()
                    return

                db.carica_documento_pdf(
                    barca_id=barca["id"],
                    tipo=tipo_in_caricamento["valore"],
                    nome_file=file_scelto.name,
                    file_bytes=file_bytes,
                )
                tipo_in_caricamento["valore"] = None
                if on_refresh:
                    on_refresh()
            except Exception as err:
                msg_doc.value = f"Errore caricamento PDF: {err}"
                page.update()

        file_picker.on_result = on_pdf_selezionato

    tipi_documento = [
        ("stazza", "Certificato di Stazza"),
        ("assicurazione", "Assicurazione"),
    ]

    for tipo_key, etichetta in tipi_documento:
        doc_esistente = docs.get(tipo_key)

        azione_pick = (
            ft.PickFiles(
                file_picker=file_picker,
                dialog_title=f"Seleziona PDF - {etichetta}",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["pdf"],
                allow_multiple=False,
                with_data=True,
            )
            if file_picker
            else None
        )

        def prepara_tipo(e, t=tipo_key):
            tipo_in_caricamento["valore"] = t

        if doc_esistente:
            url_pdf = None
            try:
                url_pdf = db.get_url_download_documento(doc_esistente["storage_path"])
            except Exception:
                url_pdf = None

            def cancella_pdf(e, d_id=doc_esistente["id"], path=doc_esistente["storage_path"]):
                try:
                    db.elimina_documento_pdf(d_id, path)
                    if on_refresh:
                        on_refresh()
                except Exception as err:
                    msg_doc.value = f"Errore eliminazione PDF: {err}"
                    page.update()

            azioni = []
            if url_pdf:
                azioni.append(
                    ft.IconButton(
                        icon=ft.Icons.OPEN_IN_NEW,
                        icon_color=ft.Colors.BLUE_700,
                        tooltip="Apri / Scarica PDF",
                        action=ft.OpenUrl(url_pdf),
                    )
                )
            if puo_modificare:
                azioni.append(
                    ft.IconButton(
                        icon=ft.Icons.UPLOAD_FILE,
                        icon_color=ft.Colors.ORANGE_700,
                        tooltip="Sostituisci PDF",
                        action=azione_pick,
                        on_click=prepara_tipo,
                    )
                )
                azioni.append(
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color=ft.Colors.RED_600,
                        tooltip="Elimina PDF",
                        on_click=cancella_pdf,
                    )
                )

            card_doc = ft.Container(
                content=ft.Row(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.PICTURE_AS_PDF, color=ft.Colors.RED_700, size=24),
                                ft.Column(
                                    [
                                        ft.Text(etichetta, weight=ft.FontWeight.BOLD, size=13),
                                        ft.Text(doc_esistente["nome_file"], size=11, color=ft.Colors.GREY_700),
                                    ],
                                    spacing=1,
                                ),
                            ]
                        ),
                        ft.Row(azioni, spacing=0),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=10,
                border=ft.Border.all(1, ft.Colors.GREY_300),
                border_radius=8,
            )
        else:
            btn_carica = (
                ft.OutlinedButton(
                    "Carica PDF",
                    icon=ft.Icons.UPLOAD_FILE,
                    action=azione_pick,
                    on_click=prepara_tipo,
                )
                if puo_modificare
                else ft.Text("Non caricato", size=12, italic=True, color=ft.Colors.GREY_600)
            )

            card_doc = ft.Container(
                content=ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(etichetta, weight=ft.FontWeight.BOLD, size=13),
                                ft.Text("Nessun file caricato", size=11, color=ft.Colors.GREY_600),
                            ],
                            spacing=1,
                        ),
                        btn_carica,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=10,
                border=ft.Border.all(1, ft.Colors.GREY_300),
                border_radius=8,
            )

        page.add(card_doc)

    page.add(msg_doc)

    #bottone per eliminare una barca
    if barca.get("owner_id") == (stato["user"].id if stato and stato.get("user") else None):
        def apri_conferma_elimina(e):
            def chiudi_dialog(ev):
                dlg.open = False
                page.update()

            def conferma_elimina(ev):
                dlg.open = False
                db.elimina_barca(barca["id"])
                if stato is not None:
                    stato["barca_selezionata_id"] = None
                if on_refresh:
                    on_refresh()

            dlg = ft.AlertDialog(
                modal=True,
                title=ft.Text("Elimina barca"),
                content=ft.Text(
                    f"Vuoi davvero eliminare '{barca['nome_barca']}'? Verranno cancellati anche baseline, vele, log e PDF."
                ),
                actions=[
                    ft.TextButton("Annulla", on_click=chiudi_dialog),
                    ft.Button(
                        "Elimina definitivamente",
                        bgcolor=ft.Colors.RED_700,
                        color=ft.Colors.WHITE,
                        on_click=conferma_elimina,
                    ),
                ],
            )
            page.overlay.append(dlg)
            dlg.open = True
            page.update()

        page.add(
            ft.Divider(height=25),
            ft.OutlinedButton(
                "Elimina questa barca",
                icon=ft.Icons.DELETE_FOREVER,
                icon_color=ft.Colors.RED_700,
                style=ft.ButtonStyle(color=ft.Colors.RED_700),
                width=370,
                on_click=apri_conferma_elimina,
            ),
        )

    page.update()