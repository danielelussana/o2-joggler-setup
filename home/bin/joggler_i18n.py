"""Testi dell'interfaccia del Joggler in piu' lingue.
La lingua e' in ~/.config/joggler-lang (it, en, fr, de, es, pt); se manca o non e' valida: italiano.
Le chiavi sono i testi italiani: t("Indietro") -> "Back" in inglese; un testo senza traduzione resta in italiano."""
import os

LANG_FILE = os.path.expanduser("~/.config/joggler-lang")
LANGUAGES = (  # codice, nome nella propria lingua
    ("it", "Italiano"), ("en", "English"), ("fr", "Français"),
    ("de", "Deutsch"), ("es", "Español"), ("pt", "Português"),
)


def read_language():
    try:
        with open(LANG_FILE, encoding="utf-8") as f:
            code = f.read().strip().lower()
    except OSError:
        code = ""
    return code if code in dict(LANGUAGES) else "it"


LANG = read_language()

T = {
    "en": {
        # barra
        "Stream": "Stream", "Browser": "Browser", "Terminale": "Terminal", "Tastiera": "Keyboard",
        "Photoframe": "Photoframe", "Desktop": "Desktop", "Sistema": "System",
        # menu Sistema
        "Indirizzi": "Addresses", "Lingua e ora": "Language & time", "Lingua": "Language",
        "Formato ora": "Time format", "Automatico": "Automatic", "24 ore": "24-hour", "12 ore": "12-hour",
        "Fuso orario": "Time zone", "Cambio fuso orario non riuscito": "Time zone change failed",
        "Aggiornamenti": "Updates", "Cartella condivisa": "Shared folder",
        "Ricerca aggiornamenti...": "Checking for updates...",
        "Impossibile cercare gli aggiornamenti: controlla la rete": "Cannot check for updates: check the network",
        "Il sistema è aggiornato": "The system is up to date",
        "Aggiornamenti disponibili: %d": "Updates available: %d", "Installa": "Install",
        "Installazione in corso...\nNon spegnere il Joggler.": "Installing...\nDo not turn off the Joggler.",
        "Aggiornamento completato": "Update complete",
        "Aggiornamento completato: riavvia per finire": "Update complete: restart to finish",
        "Aggiornamento non riuscito": "Update failed",
        "Attiva: la cartella \"public\" è visibile in rete senza password":
            "On: the \"public\" folder is visible on the network without a password",
        "Disattivata: la cartella \"public\" non è visibile in rete":
            "Off: the \"public\" folder is not visible on the network",
        "Attiva": "Turn on", "Disattiva": "Turn off", "Attendere...": "Please wait...",
        "Applicazioni": "Apps", "Spegni schermo": "Screen off",
        "Pagina iniziale\ndel browser": "Browser\nhome page", "Indirizzo\ndello stream": "Stream\naddress",
        "Rete Wi-Fi": "Wi-Fi network", "Calibra touch": "Calibrate touch",
        "Password utente": "User password", "Colori terminale": "Terminal colors",
        "Riavvia": "Restart", "Spegni": "Shut down", ": tocca ancora": ": tap again",
        # pagine comuni
        "Indietro": "Back", "Annulla": "Cancel", "Cancella": "Clear", "Mostra": "Show", "Salva": "Save",
        # password
        "Almeno 6 caratteri": "At least 6 characters",
        "Le due password non coincidono": "The two passwords do not match",
        "Password cambiata": "Password changed", "Cambio password non riuscito": "Password change failed",
        "Ripeti la nuova password": "Repeat the new password", "Nuova password di %s": "New password for %s",
        # colori terminale
        "Chiaro": "Light", "Scuro": "Dark", "Verde": "Green", "Ambra": "Amber", "Blu": "Blue",
        "Colori salvati: chiudi e riapri il terminale": "Colors saved: close and reopen the terminal",
        # indirizzi
        "L'indirizzo deve iniziare con http:// o https://": "The address must start with http:// or https://",
        "Indirizzo dello stream": "Stream address", "Prima pagina del browser": "Browser home page",
        # Wi-Fi
        "Lettura delle reti...": "Reading networks...",
        "Impossibile leggere la configurazione Wi-Fi": "Cannot read the Wi-Fi configuration",
        "Rete principale": "Primary network", "Rete di riserva": "Backup network",
        "Ricerca delle reti...": "Searching for networks...", "Nessuna rete trovata": "No networks found",
        "Cerca": "Search", "Altro nome": "Other name", "Altre": "More",
        "Scrivi il nome della rete": "Enter the network name", "Nome della rete Wi-Fi": "Wi-Fi network name",
        "Almeno 8 caratteri (vuota = rete aperta)": "At least 8 characters (empty = open network)",
        "Collegamento a %s...\nPuo' richiedere circa un minuto.": "Connecting to %s...\nThis may take about a minute.",
        "Errore nel cambio rete": "Network change failed", "Password di %s": "Password for %s",
        # messaggi dell'helper Wi-Fi
        "Richiesta non valida": "Invalid request", "Nome rete non valido": "Invalid network name",
        "La password deve avere da 8 a 63 caratteri": "The password must be 8 to 63 characters long",
        "Rete gia' usata nell'altra posizione": "Network already used in the other slot",
        "Collegato a %s": "Connected to %s",
        "Collegamento non riuscito: ripristinata la configurazione precedente":
            "Connection failed: previous configuration restored",
        "Errore: %s": "Error: %s",
        # applicazioni
        "Chiudi": "Close", "Nessuna applicazione aperta": "No open apps", "Aggiorna": "Refresh",
        "finestra": "window",
        # photoframe
        "Nessuna immagine": "No images",
        "Copia le foto nella cartella condivisa \"public\"": "Copy photos to the shared folder \"public\"",
        "Tocca per chiudere": "Tap to close",
        # browser
        "Nessun segnalibro.\nApri una pagina e tocca ☆ per aggiungerla.":
            "No bookmarks.\nOpen a page and tap ☆ to add it.",
    },
    "fr": {
        "Stream": "Flux", "Browser": "Navigateur", "Terminale": "Terminal", "Tastiera": "Clavier",
        "Photoframe": "Diaporama", "Desktop": "Bureau", "Sistema": "Système",
        "Indirizzi": "Adresses", "Lingua e ora": "Langue et heure", "Lingua": "Langue",
        "Formato ora": "Format de l'heure", "Automatico": "Automatique", "24 ore": "24 heures",
        "12 ore": "12 heures", "Fuso orario": "Fuseau horaire",
        "Cambio fuso orario non riuscito": "Échec du changement de fuseau horaire",
        "Aggiornamenti": "Mises à jour", "Cartella condivisa": "Dossier partagé",
        "Ricerca aggiornamenti...": "Recherche des mises à jour...",
        "Impossibile cercare gli aggiornamenti: controlla la rete":
            "Impossible de rechercher les mises à jour : vérifiez le réseau",
        "Il sistema è aggiornato": "Le système est à jour",
        "Aggiornamenti disponibili: %d": "Mises à jour disponibles : %d", "Installa": "Installer",
        "Installazione in corso...\nNon spegnere il Joggler.": "Installation en cours...\nN'éteignez pas le Joggler.",
        "Aggiornamento completato": "Mise à jour terminée",
        "Aggiornamento completato: riavvia per finire": "Mise à jour terminée : redémarrez pour finir",
        "Aggiornamento non riuscito": "Échec de la mise à jour",
        "Attiva: la cartella \"public\" è visibile in rete senza password":
            "Activé : le dossier « public » est visible sur le réseau sans mot de passe",
        "Disattivata: la cartella \"public\" non è visibile in rete":
            "Désactivé : le dossier « public » n'est pas visible sur le réseau",
        "Attiva": "Activer", "Disattiva": "Désactiver", "Attendere...": "Veuillez patienter...",
        "Applicazioni": "Applications", "Spegni schermo": "Éteindre l'écran",
        "Pagina iniziale\ndel browser": "Page d'accueil\ndu navigateur", "Indirizzo\ndello stream": "Adresse\ndu flux",
        "Rete Wi-Fi": "Réseau Wi-Fi", "Calibra touch": "Calibrer le tactile",
        "Password utente": "Mot de passe", "Colori terminale": "Couleurs du terminal",
        "Riavvia": "Redémarrer", "Spegni": "Éteindre", ": tocca ancora": " : retouchez",
        "Indietro": "Retour", "Annulla": "Annuler", "Cancella": "Effacer", "Mostra": "Afficher",
        "Salva": "Enregistrer",
        "Almeno 6 caratteri": "Au moins 6 caractères",
        "Le due password non coincidono": "Les deux mots de passe ne correspondent pas",
        "Password cambiata": "Mot de passe modifié",
        "Cambio password non riuscito": "Échec du changement de mot de passe",
        "Ripeti la nuova password": "Répétez le nouveau mot de passe",
        "Nuova password di %s": "Nouveau mot de passe de %s",
        "Chiaro": "Clair", "Scuro": "Sombre", "Verde": "Vert", "Ambra": "Ambre", "Blu": "Bleu",
        "Colori salvati: chiudi e riapri il terminale": "Couleurs enregistrées : fermez et rouvrez le terminal",
        "L'indirizzo deve iniziare con http:// o https://": "L'adresse doit commencer par http:// ou https://",
        "Indirizzo dello stream": "Adresse du flux", "Prima pagina del browser": "Page d'accueil du navigateur",
        "Lettura delle reti...": "Lecture des réseaux...",
        "Impossibile leggere la configurazione Wi-Fi": "Impossible de lire la configuration Wi-Fi",
        "Rete principale": "Réseau principal", "Rete di riserva": "Réseau de secours",
        "Ricerca delle reti...": "Recherche des réseaux...", "Nessuna rete trovata": "Aucun réseau trouvé",
        "Cerca": "Rechercher", "Altro nome": "Autre nom", "Altre": "Plus",
        "Scrivi il nome della rete": "Saisissez le nom du réseau", "Nome della rete Wi-Fi": "Nom du réseau Wi-Fi",
        "Almeno 8 caratteri (vuota = rete aperta)": "Au moins 8 caractères (vide = réseau ouvert)",
        "Collegamento a %s...\nPuo' richiedere circa un minuto.":
            "Connexion à %s...\nCela peut prendre environ une minute.",
        "Errore nel cambio rete": "Échec du changement de réseau", "Password di %s": "Mot de passe de %s",
        "Richiesta non valida": "Requête non valide", "Nome rete non valido": "Nom de réseau non valide",
        "La password deve avere da 8 a 63 caratteri": "Le mot de passe doit comporter de 8 à 63 caractères",
        "Rete gia' usata nell'altra posizione": "Réseau déjà utilisé dans l'autre emplacement",
        "Collegato a %s": "Connecté à %s",
        "Collegamento non riuscito: ripristinata la configurazione precedente":
            "Échec de la connexion : configuration précédente restaurée",
        "Errore: %s": "Erreur : %s",
        "Chiudi": "Fermer", "Nessuna applicazione aperta": "Aucune application ouverte",
        "Aggiorna": "Actualiser", "finestra": "fenêtre",
        "Nessuna immagine": "Aucune image",
        "Copia le foto nella cartella condivisa \"public\"": "Copiez les photos dans le dossier partagé « public »",
        "Tocca per chiudere": "Touchez pour fermer",
        "Nessun segnalibro.\nApri una pagina e tocca ☆ per aggiungerla.":
            "Aucun favori.\nOuvrez une page et touchez ☆ pour l'ajouter.",
    },
    "de": {
        "Stream": "Stream", "Browser": "Browser", "Terminale": "Terminal", "Tastiera": "Tastatur",
        "Photoframe": "Diashow", "Desktop": "Desktop", "Sistema": "System",
        "Indirizzi": "Adressen", "Lingua e ora": "Sprache und Zeit", "Lingua": "Sprache",
        "Formato ora": "Zeitformat", "Automatico": "Automatisch", "24 ore": "24 Stunden",
        "12 ore": "12 Stunden", "Fuso orario": "Zeitzone",
        "Cambio fuso orario non riuscito": "Zeitzonenwechsel fehlgeschlagen",
        "Aggiornamenti": "Updates", "Cartella condivisa": "Freigabeordner",
        "Ricerca aggiornamenti...": "Suche nach Updates...",
        "Impossibile cercare gli aggiornamenti: controlla la rete":
            "Suche nach Updates nicht möglich: Netzwerk prüfen",
        "Il sistema è aggiornato": "Das System ist aktuell",
        "Aggiornamenti disponibili: %d": "Verfügbare Updates: %d", "Installa": "Installieren",
        "Installazione in corso...\nNon spegnere il Joggler.": "Installation läuft...\nJoggler nicht ausschalten.",
        "Aggiornamento completato": "Update abgeschlossen",
        "Aggiornamento completato: riavvia per finire": "Update abgeschlossen: zum Abschluss neu starten",
        "Aggiornamento non riuscito": "Update fehlgeschlagen",
        "Attiva: la cartella \"public\" è visibile in rete senza password":
            "Aktiv: Der Ordner „public“ ist im Netzwerk ohne Passwort sichtbar",
        "Disattivata: la cartella \"public\" non è visibile in rete":
            "Aus: Der Ordner „public“ ist im Netzwerk nicht sichtbar",
        "Attiva": "Einschalten", "Disattiva": "Ausschalten", "Attendere...": "Bitte warten...",
        "Applicazioni": "Anwendungen", "Spegni schermo": "Bildschirm aus",
        "Pagina iniziale\ndel browser": "Startseite\ndes Browsers", "Indirizzo\ndello stream": "Stream-\nAdresse",
        "Rete Wi-Fi": "WLAN", "Calibra touch": "Touch kalibrieren",
        "Password utente": "Benutzerpasswort", "Colori terminale": "Terminalfarben",
        "Riavvia": "Neu starten", "Spegni": "Ausschalten", ": tocca ancora": ": nochmal",
        "Indietro": "Zurück", "Annulla": "Abbrechen", "Cancella": "Löschen", "Mostra": "Zeigen",
        "Salva": "Speichern",
        "Almeno 6 caratteri": "Mindestens 6 Zeichen",
        "Le due password non coincidono": "Die Passwörter stimmen nicht überein",
        "Password cambiata": "Passwort geändert", "Cambio password non riuscito": "Passwortänderung fehlgeschlagen",
        "Ripeti la nuova password": "Neues Passwort wiederholen", "Nuova password di %s": "Neues Passwort für %s",
        "Chiaro": "Hell", "Scuro": "Dunkel", "Verde": "Grün", "Ambra": "Bernstein", "Blu": "Blau",
        "Colori salvati: chiudi e riapri il terminale": "Farben gespeichert: Terminal schließen und neu öffnen",
        "L'indirizzo deve iniziare con http:// o https://": "Die Adresse muss mit http:// oder https:// beginnen",
        "Indirizzo dello stream": "Stream-Adresse", "Prima pagina del browser": "Startseite des Browsers",
        "Lettura delle reti...": "Netzwerke werden gelesen...",
        "Impossibile leggere la configurazione Wi-Fi": "WLAN-Konfiguration kann nicht gelesen werden",
        "Rete principale": "Hauptnetzwerk", "Rete di riserva": "Ersatznetzwerk",
        "Ricerca delle reti...": "Netzwerke werden gesucht...", "Nessuna rete trovata": "Keine Netzwerke gefunden",
        "Cerca": "Suchen", "Altro nome": "Anderer Name", "Altre": "Weitere",
        "Scrivi il nome della rete": "Netzwerknamen eingeben", "Nome della rete Wi-Fi": "WLAN-Name",
        "Almeno 8 caratteri (vuota = rete aperta)": "Mindestens 8 Zeichen (leer = offenes Netz)",
        "Collegamento a %s...\nPuo' richiedere circa un minuto.":
            "Verbinde mit %s...\nDas kann etwa eine Minute dauern.",
        "Errore nel cambio rete": "Netzwerkwechsel fehlgeschlagen", "Password di %s": "Passwort für %s",
        "Richiesta non valida": "Ungültige Anfrage", "Nome rete non valido": "Ungültiger Netzwerkname",
        "La password deve avere da 8 a 63 caratteri": "Das Passwort muss 8 bis 63 Zeichen lang sein",
        "Rete gia' usata nell'altra posizione": "Netzwerk wird bereits im anderen Platz verwendet",
        "Collegato a %s": "Verbunden mit %s",
        "Collegamento non riuscito: ripristinata la configurazione precedente":
            "Verbindung fehlgeschlagen: vorherige Konfiguration wiederhergestellt",
        "Errore: %s": "Fehler: %s",
        "Chiudi": "Schließen", "Nessuna applicazione aperta": "Keine Anwendungen geöffnet",
        "Aggiorna": "Aktualisieren", "finestra": "Fenster",
        "Nessuna immagine": "Keine Bilder",
        "Copia le foto nella cartella condivisa \"public\"": "Fotos in den freigegebenen Ordner „public“ kopieren",
        "Tocca per chiudere": "Zum Schließen tippen",
        "Nessun segnalibro.\nApri una pagina e tocca ☆ per aggiungerla.":
            "Keine Lesezeichen.\nSeite öffnen und ☆ tippen, um sie hinzuzufügen.",
    },
    "es": {
        "Stream": "Stream", "Browser": "Navegador", "Terminale": "Terminal", "Tastiera": "Teclado",
        "Photoframe": "Fotos", "Desktop": "Escritorio", "Sistema": "Sistema",
        "Indirizzi": "Direcciones", "Lingua e ora": "Idioma y hora", "Lingua": "Idioma",
        "Formato ora": "Formato de hora", "Automatico": "Automático", "24 ore": "24 horas",
        "12 ore": "12 horas", "Fuso orario": "Zona horaria",
        "Cambio fuso orario non riuscito": "No se pudo cambiar la zona horaria",
        "Aggiornamenti": "Actualizaciones", "Cartella condivisa": "Carpeta compartida",
        "Ricerca aggiornamenti...": "Buscando actualizaciones...",
        "Impossibile cercare gli aggiornamenti: controlla la rete":
            "No se pueden buscar actualizaciones: comprueba la red",
        "Il sistema è aggiornato": "El sistema está actualizado",
        "Aggiornamenti disponibili: %d": "Actualizaciones disponibles: %d", "Installa": "Instalar",
        "Installazione in corso...\nNon spegnere il Joggler.": "Instalando...\nNo apagues el Joggler.",
        "Aggiornamento completato": "Actualización completada",
        "Aggiornamento completato: riavvia per finire": "Actualización completada: reinicia para terminar",
        "Aggiornamento non riuscito": "La actualización falló",
        "Attiva: la cartella \"public\" è visibile in rete senza password":
            "Activada: la carpeta \"public\" es visible en la red sin contraseña",
        "Disattivata: la cartella \"public\" non è visibile in rete":
            "Desactivada: la carpeta \"public\" no es visible en la red",
        "Attiva": "Activar", "Disattiva": "Desactivar", "Attendere...": "Espera...",
        "Applicazioni": "Aplicaciones", "Spegni schermo": "Apagar pantalla",
        "Pagina iniziale\ndel browser": "Página de inicio\ndel navegador", "Indirizzo\ndello stream": "Dirección\ndel stream",
        "Rete Wi-Fi": "Red Wi-Fi", "Calibra touch": "Calibrar táctil",
        "Password utente": "Contraseña", "Colori terminale": "Colores del terminal",
        "Riavvia": "Reiniciar", "Spegni": "Apagar", ": tocca ancora": ": toca otra vez",
        "Indietro": "Atrás", "Annulla": "Cancelar", "Cancella": "Borrar", "Mostra": "Mostrar",
        "Salva": "Guardar",
        "Almeno 6 caratteri": "Al menos 6 caracteres",
        "Le due password non coincidono": "Las dos contraseñas no coinciden",
        "Password cambiata": "Contraseña cambiada", "Cambio password non riuscito": "No se pudo cambiar la contraseña",
        "Ripeti la nuova password": "Repite la nueva contraseña", "Nuova password di %s": "Nueva contraseña de %s",
        "Chiaro": "Claro", "Scuro": "Oscuro", "Verde": "Verde", "Ambra": "Ámbar", "Blu": "Azul",
        "Colori salvati: chiudi e riapri il terminale": "Colores guardados: cierra y vuelve a abrir el terminal",
        "L'indirizzo deve iniziare con http:// o https://": "La dirección debe empezar por http:// o https://",
        "Indirizzo dello stream": "Dirección del stream", "Prima pagina del browser": "Página de inicio del navegador",
        "Lettura delle reti...": "Leyendo redes...",
        "Impossibile leggere la configurazione Wi-Fi": "No se puede leer la configuración Wi-Fi",
        "Rete principale": "Red principal", "Rete di riserva": "Red de reserva",
        "Ricerca delle reti...": "Buscando redes...", "Nessuna rete trovata": "No se encontraron redes",
        "Cerca": "Buscar", "Altro nome": "Otro nombre", "Altre": "Más",
        "Scrivi il nome della rete": "Escribe el nombre de la red", "Nome della rete Wi-Fi": "Nombre de la red Wi-Fi",
        "Almeno 8 caratteri (vuota = rete aperta)": "Al menos 8 caracteres (vacía = red abierta)",
        "Collegamento a %s...\nPuo' richiedere circa un minuto.":
            "Conectando a %s...\nPuede tardar alrededor de un minuto.",
        "Errore nel cambio rete": "Error al cambiar de red", "Password di %s": "Contraseña de %s",
        "Richiesta non valida": "Solicitud no válida", "Nome rete non valido": "Nombre de red no válido",
        "La password deve avere da 8 a 63 caratteri": "La contraseña debe tener entre 8 y 63 caracteres",
        "Rete gia' usata nell'altra posizione": "Red ya usada en la otra posición",
        "Collegato a %s": "Conectado a %s",
        "Collegamento non riuscito: ripristinata la configurazione precedente":
            "Conexión fallida: se restauró la configuración anterior",
        "Errore: %s": "Error: %s",
        "Chiudi": "Cerrar", "Nessuna applicazione aperta": "Ninguna aplicación abierta",
        "Aggiorna": "Actualizar", "finestra": "ventana",
        "Nessuna immagine": "No hay imágenes",
        "Copia le foto nella cartella condivisa \"public\"": "Copia las fotos en la carpeta compartida \"public\"",
        "Tocca per chiudere": "Toca para cerrar",
        "Nessun segnalibro.\nApri una pagina e tocca ☆ per aggiungerla.":
            "No hay marcadores.\nAbre una página y toca ☆ para añadirla.",
    },
    "pt": {
        "Stream": "Stream", "Browser": "Navegador", "Terminale": "Terminal", "Tastiera": "Teclado",
        "Photoframe": "Fotos", "Desktop": "Desktop", "Sistema": "Sistema",
        "Indirizzi": "Endereços", "Lingua e ora": "Idioma e hora", "Lingua": "Idioma",
        "Formato ora": "Formato da hora", "Automatico": "Automático", "24 ore": "24 horas",
        "12 ore": "12 horas", "Fuso orario": "Fuso horário",
        "Cambio fuso orario non riuscito": "Falha ao alterar o fuso horário",
        "Aggiornamenti": "Atualizações", "Cartella condivisa": "Pasta compartilhada",
        "Ricerca aggiornamenti...": "Procurando atualizações...",
        "Impossibile cercare gli aggiornamenti: controlla la rete":
            "Não foi possível procurar atualizações: verifique a rede",
        "Il sistema è aggiornato": "O sistema está atualizado",
        "Aggiornamenti disponibili: %d": "Atualizações disponíveis: %d", "Installa": "Instalar",
        "Installazione in corso...\nNon spegnere il Joggler.": "Instalando...\nNão desligue o Joggler.",
        "Aggiornamento completato": "Atualização concluída",
        "Aggiornamento completato: riavvia per finire": "Atualização concluída: reinicie para terminar",
        "Aggiornamento non riuscito": "Falha na atualização",
        "Attiva: la cartella \"public\" è visibile in rete senza password":
            "Ativada: a pasta \"public\" está visível na rede sem senha",
        "Disattivata: la cartella \"public\" non è visibile in rete":
            "Desativada: a pasta \"public\" não está visível na rede",
        "Attiva": "Ativar", "Disattiva": "Desativar", "Attendere...": "Aguarde...",
        "Applicazioni": "Aplicativos", "Spegni schermo": "Desligar tela",
        "Pagina iniziale\ndel browser": "Página inicial\ndo navegador", "Indirizzo\ndello stream": "Endereço\ndo stream",
        "Rete Wi-Fi": "Rede Wi-Fi", "Calibra touch": "Calibrar toque",
        "Password utente": "Senha do usuário", "Colori terminale": "Cores do terminal",
        "Riavvia": "Reiniciar", "Spegni": "Desligar", ": tocca ancora": ": toque de novo",
        "Indietro": "Voltar", "Annulla": "Cancelar", "Cancella": "Limpar", "Mostra": "Mostrar",
        "Salva": "Salvar",
        "Almeno 6 caratteri": "Pelo menos 6 caracteres",
        "Le due password non coincidono": "As duas senhas não coincidem",
        "Password cambiata": "Senha alterada", "Cambio password non riuscito": "Falha ao alterar a senha",
        "Ripeti la nuova password": "Repita a nova senha", "Nuova password di %s": "Nova senha de %s",
        "Chiaro": "Claro", "Scuro": "Escuro", "Verde": "Verde", "Ambra": "Âmbar", "Blu": "Azul",
        "Colori salvati: chiudi e riapri il terminale": "Cores salvas: feche e reabra o terminal",
        "L'indirizzo deve iniziare con http:// o https://": "O endereço deve começar com http:// ou https://",
        "Indirizzo dello stream": "Endereço do stream", "Prima pagina del browser": "Página inicial do navegador",
        "Lettura delle reti...": "Lendo redes...",
        "Impossibile leggere la configurazione Wi-Fi": "Não foi possível ler a configuração Wi-Fi",
        "Rete principale": "Rede principal", "Rete di riserva": "Rede reserva",
        "Ricerca delle reti...": "Procurando redes...", "Nessuna rete trovata": "Nenhuma rede encontrada",
        "Cerca": "Procurar", "Altro nome": "Outro nome", "Altre": "Mais",
        "Scrivi il nome della rete": "Digite o nome da rede", "Nome della rete Wi-Fi": "Nome da rede Wi-Fi",
        "Almeno 8 caratteri (vuota = rete aperta)": "Pelo menos 8 caracteres (vazia = rede aberta)",
        "Collegamento a %s...\nPuo' richiedere circa un minuto.":
            "Conectando a %s...\nPode levar cerca de um minuto.",
        "Errore nel cambio rete": "Falha ao trocar de rede", "Password di %s": "Senha de %s",
        "Richiesta non valida": "Solicitação inválida", "Nome rete non valido": "Nome de rede inválido",
        "La password deve avere da 8 a 63 caratteri": "A senha deve ter de 8 a 63 caracteres",
        "Rete gia' usata nell'altra posizione": "Rede já usada na outra posição",
        "Collegato a %s": "Conectado a %s",
        "Collegamento non riuscito: ripristinata la configurazione precedente":
            "Falha na conexão: configuração anterior restaurada",
        "Errore: %s": "Erro: %s",
        "Chiudi": "Fechar", "Nessuna applicazione aperta": "Nenhum aplicativo aberto",
        "Aggiorna": "Atualizar", "finestra": "janela",
        "Nessuna immagine": "Nenhuma imagem",
        "Copia le foto nella cartella condivisa \"public\"": "Copie as fotos para a pasta compartilhada \"public\"",
        "Tocca per chiudere": "Toque para fechar",
        "Nessun segnalibro.\nApri una pagina e tocca ☆ per aggiungerla.":
            "Nenhum favorito.\nAbra uma página e toque em ☆ para adicioná-la.",
    },
}

DAYS = {
    "it": ("Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"),
    "en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"),
    "fr": ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"),
    "de": ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"),
    "es": ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"),
    "pt": ("Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"),
}
MONTHS = {
    "it": ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
           "agosto", "settembre", "ottobre", "novembre", "dicembre"),
    "en": ("January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"),
    "fr": ("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"),
    "de": ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
           "August", "September", "Oktober", "November", "Dezember"),
    "es": ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
           "agosto", "septiembre", "octubre", "noviembre", "diciembre"),
    "pt": ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
           "agosto", "setembro", "outubro", "novembro", "dezembro"),
}
DATE_FORMAT = {  # d = giorno, m = mese, y = anno
    "it": "{d} {m} {y}", "en": "{m} {d}, {y}", "fr": "{d} {m} {y}",
    "de": "{d}. {m} {y}", "es": "{d} {m} {y}", "pt": "{d} {m} {y}",   # senza "de": non starebbe
}


HOUR12_LANGS = ("en",)   # lingue con l'orologio a 12 ore (AM/PM) come predefinito
CLOCK_FILE = os.path.expanduser("~/.config/joggler-clock")   # auto | 24 | 12


def read_hour_mode():
    try:
        with open(CLOCK_FILE, encoding="utf-8") as f:
            mode = f.read().strip()
    except OSError:
        mode = ""
    return mode if mode in ("auto", "24", "12") else "auto"


HOUR_MODE = read_hour_mode()


def set_hour_mode(mode):
    global HOUR_MODE
    os.makedirs(os.path.dirname(CLOCK_FILE), exist_ok=True)
    with open(CLOCK_FILE, "w", encoding="utf-8") as f:
        f.write(mode + "\n")
    HOUR_MODE = mode


def hour12():
    return HOUR_MODE == "12" or (HOUR_MODE == "auto" and LANG in HOUR12_LANGS)


def time_parts(tm):
    """Ora del desktop: (testo, suffisso). 24 ore: ("09:05", ""); 12 ore: ("9:05", "AM")."""
    if hour12():
        return "%d:%02d" % (tm.tm_hour % 12 or 12, tm.tm_min), ("AM" if tm.tm_hour < 12 else "PM")
    return "%02d:%02d" % (tm.tm_hour, tm.tm_min), ""


def t(text):
    return T.get(LANG, {}).get(text, text)


def weekday(tm):
    return DAYS[LANG][tm.tm_wday]


def date_text(tm):
    return DATE_FORMAT[LANG].format(d=tm.tm_mday, m=MONTHS[LANG][tm.tm_mon - 1], y=tm.tm_year)


# Schermo, Immagini, stato Wi-Fi e informazioni di sistema
_KEYS = ("Schermo", "Immagini", "Giorno", "Notte", "Luminosità", "Luminosità attenuata", "Attenua dopo",
         "Spegni dopo", "Inizio notte", "Fine notte", "Mai", "Secondi per foto", "Dissolvenza", "Nessuna",
         "Ordine", "Casuale", "In ordine", "Sfondo", "Scegli sfondo", "Originale", "Sfondo cambiato",
         "Immagine non leggibile", "Nessuna immagine in public", "Disco: %s liberi su %s",
         "Memoria: %s liberi su %s", "Acceso da %s", "%d g", "Non collegato", "Indirizzo IP %s",
         "Segnale %d dBm (%s)", "ottimo", "buono", "discreto", "debole")
_VALUES = {
    "en": ("Screen", "Pictures", "Day", "Night", "Brightness", "Dimmed brightness", "Dim after",
           "Turn off after", "Night starts", "Night ends", "Never", "Seconds per photo", "Fade", "None",
           "Order", "Random", "In order", "Wallpaper", "Choose wallpaper", "Original", "Wallpaper changed",
           "Unreadable picture", "No pictures in public", "Disk: %s free of %s",
           "Memory: %s free of %s", "Up for %s", "%d d", "Not connected", "IP address %s",
           "Signal %d dBm (%s)", "excellent", "good", "fair", "weak"),
    "fr": ("Écran", "Images", "Jour", "Nuit", "Luminosité", "Luminosité réduite", "Réduire après",
           "Éteindre après", "Début de nuit", "Fin de nuit", "Jamais", "Secondes par photo", "Fondu", "Aucun",
           "Ordre", "Aléatoire", "Dans l'ordre", "Fond d'écran", "Choisir le fond", "Original",
           "Fond d'écran changé", "Image illisible", "Aucune image dans public", "Disque : %s libres sur %s",
           "Mémoire : %s libres sur %s", "Allumé depuis %s", "%d j", "Non connecté", "Adresse IP %s",
           "Signal %d dBm (%s)", "excellent", "bon", "moyen", "faible"),
    "de": ("Bildschirm", "Bilder", "Tag", "Nacht", "Helligkeit", "Gedimmt", "Dimmen nach",
           "Aus nach", "Nachtbeginn", "Nachtende", "Nie", "Sekunden pro Foto", "Überblendung", "Keine",
           "Reihenfolge", "Zufällig", "Der Reihe nach", "Hintergrund", "Hintergrund wählen", "Original",
           "Hintergrund geändert", "Bild nicht lesbar", "Keine Bilder in public", "Speicher: %s frei von %s",
           "RAM: %s frei von %s", "Läuft seit %s", "%d T", "Nicht verbunden", "IP-Adresse %s",
           "Signal %d dBm (%s)", "sehr gut", "gut", "mäßig", "schwach"),
    "es": ("Pantalla", "Imágenes", "Día", "Noche", "Brillo", "Brillo atenuado", "Atenuar tras",
           "Apagar tras", "Inicio noche", "Fin noche", "Nunca", "Segundos por foto", "Fundido", "Ninguno",
           "Orden", "Aleatorio", "En orden", "Fondo", "Elegir fondo", "Original", "Fondo cambiado",
           "Imagen ilegible", "No hay imágenes en public", "Disco: %s libres de %s",
           "Memoria: %s libres de %s", "Encendido hace %s", "%d d", "No conectado", "Dirección IP %s",
           "Señal %d dBm (%s)", "excelente", "buena", "regular", "débil"),
    "pt": ("Tela", "Imagens", "Dia", "Noite", "Brilho", "Brilho reduzido", "Reduzir após",
           "Desligar após", "Início da noite", "Fim da noite", "Nunca", "Segundos por foto", "Transição",
           "Nenhuma", "Ordem", "Aleatória", "Em ordem", "Fundo", "Escolher fundo", "Original", "Fundo alterado",
           "Imagem ilegível", "Nenhuma imagem em public", "Disco: %s livres de %s",
           "Memória: %s livres de %s", "Ligado há %s", "%d d", "Não conectado", "Endereço IP %s",
           "Sinal %d dBm (%s)", "excelente", "bom", "razoável", "fraco"),
}
for _code, _values in _VALUES.items():
    assert len(_values) == len(_KEYS), _code
    T[_code].update(zip(_KEYS, _values))
for _code, _word in (("en", "Previous"), ("fr", "Précédent"), ("de", "Vorheriges"), ("es", "Anterior"),
                     ("pt", "Anterior")):
    T[_code]["Precedente"] = _word
