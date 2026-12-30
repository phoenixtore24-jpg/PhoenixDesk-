# Phoenix Desk - personnalisation de RustDesk avant compilation
# (nom, serveur, clé, icônes). Lancé automatiquement par .github/workflows/phoenixdesk.yml
import pathlib, shutil, sys

SERVEUR = "phoenixdesk.duckdns.org"
CLE = "wUyXlGkl2hVqFVKCKD++Ue4l96DuNMbrVkI4lvynBdI="
NOM = "PhoenixDesk"            # nom interne (sans espace)
NOM_AFFICHE = "Phoenix Desk"
DESCRIPTION = "Phoenix Desk - Assistance a distance Phoenixtore"

racine = pathlib.Path(__file__).resolve().parent
icones = racine
erreurs = []

def remplacer(fichier, ancien, nouveau, obligatoire=True):
    p = racine / fichier
    txt = p.read_text(encoding="utf-8")
    if ancien not in txt:
        (erreurs.append if obligatoire else print)(f"Introuvable dans {fichier} : {ancien}")
        return
    p.write_text(txt.replace(ancien, nouveau), encoding="utf-8")
    print(f"OK {fichier} : {ancien[:50]}")

# 1. Serveur, clé et nom de l'application
cfg = "libs/hbb_common/src/config.rs"
remplacer(cfg, '&["rs-ny.rustdesk.com"]', f'&["{SERVEUR}"]')
remplacer(cfg, 'RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw="', f'RS_PUB_KEY: &str = "{CLE}"')
remplacer(cfg, 'APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())', f'APP_NAME: RwLock<String> = RwLock::new("{NOM}".to_owned())')

# 2. Infos visibles dans les propriétés du .exe
remplacer("flutter/windows/runner/Runner.rc", '"RustDesk Remote Desktop"', f'"{DESCRIPTION}"')
remplacer("flutter/windows/runner/Runner.rc", 'VALUE "ProductName", "RustDesk"', f'VALUE "ProductName", "{NOM_AFFICHE}"')
remplacer("Cargo.toml", 'ProductName = "RustDesk"', f'ProductName = "{NOM_AFFICHE}"', obligatoire=False)
remplacer("Cargo.toml", 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{DESCRIPTION}"', obligatoire=False)

# 3. Icônes et logos
copies = {
    "icon.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico", "flutter/assets/icon.ico"],
    "tray-icon.ico": ["res/tray-icon.ico"],
    "icon.png": ["res/icon.png"],
    "mac-icon.png": ["res/mac-icon.png"],
    "32x32.png": ["res/32x32.png"],
    "64x64.png": ["res/64x64.png"],
    "128x128.png": ["res/128x128.png"],
    "128x128@2x.png": ["res/128x128@2x.png"],
    "icon-ui.png": ["flutter/assets/icon.png"],
    "icon.svg": ["flutter/assets/icon.svg"],
    "logo.png": ["flutter/assets/logo.png"],
    "logo_light.png": ["flutter/assets/logo_light.png"],
    "logo_dark.png": ["flutter/assets/logo_dark.png"],
}
for src, dests in copies.items():
    s = icones / src
    if not s.exists():
        erreurs.append(f"Icône manquante : {s}")
        continue
    for d in dests:
        shutil.copyfile(s, racine / d)
        print(f"OK icône {d}")

# 4. Bandeau de présentation dans la fenêtre : nom, entreprise et téléphone
NOM_PRO = "Léo Oreiller"
ENTREPRISE = "By Phoenixtore"
TEL = "07 80 52 14 45"
bandeau = f"""      Align(
        alignment: Alignment.center,
        child: loadLogo(),
      ),
      Container(
        margin: const EdgeInsets.fromLTRB(16, 0, 16, 10),
        padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 8),
        decoration: BoxDecoration(
          color: const Color(0xFF2A1B6B),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          children: const [
            Text(
              '{NOM_PRO}',
              textAlign: TextAlign.center,
              style: TextStyle(
                  color: Colors.white, fontWeight: FontWeight.bold, fontSize: 15),
            ),
            Text(
              '{ENTREPRISE}',
              textAlign: TextAlign.center,
              style: TextStyle(
                  color: Color(0xFF22D3EE),
                  fontWeight: FontWeight.w600,
                  fontSize: 13),
            ),
            SizedBox(height: 6),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(Icons.phone, color: Colors.white, size: 14),
                SizedBox(width: 4),
                Text(
                  '{TEL}',
                  style: TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      fontSize: 13),
                ),
              ],
            ),
          ],
        ),
      ),"""
remplacer("flutter/lib/desktop/pages/desktop_home_page.dart",
"""      Align(
        alignment: Alignment.center,
        child: loadLogo(),
      ),""", bandeau)

# 5. Fin de séance : ouvre la page Google pour laisser un avis (côté client)
AVIS = "https://g.page/r/CUogfqw2amr3ECE/review"
sm = "flutter/lib/models/server_model.dart"
remplacer(sm, "import 'model.dart';\n",
"""import 'model.dart';
import 'package:url_launcher/url_launcher.dart';

bool _avisOuvert = false;
""")
remplacer(sm, """      if (desktopType == DesktopType.cm && _clients.isEmpty) {
        hideCmWindow();
      }
      if (isAndroid) androidUpdatekeepScreenOn();
      notifyListeners();
    } catch (e) {
      debugPrint("onClientRemove failed,error:$e");""",
f"""      if (desktopType == DesktopType.cm && _clients.isEmpty) {{
        if (!_avisOuvert) {{
          _avisOuvert = true;
          launchUrl(Uri.parse('{AVIS}'),
              mode: LaunchMode.externalApplication);
        }}
        hideCmWindow();
      }}
      if (isAndroid) androidUpdatekeepScreenOn();
      notifyListeners();
    }} catch (e) {{
      debugPrint("onClientRemove failed,error:$e");""")

# 6. Code et mot de passe en gros au centre de la fenêtre, au-dessus de « Contrôler un poste distant »
hp = "flutter/lib/desktop/pages/desktop_home_page.dart"
remplacer(hp, """      if (!isOutgoingOnly) buildIDBoard(context),
      if (!isOutgoingOnly) buildPasswordBoard(context),
""", "")
remplacer(hp, """  buildRightPane(BuildContext context) {
    return Container(
      color: Theme.of(context).scaffoldBackgroundColor,
      child: ConnectionPage(),
    );
  }""", """  buildRightPane(BuildContext context) {
    final model = gFFI.serverModel;
    const titre = TextStyle(
        fontSize: 22, fontWeight: FontWeight.bold, color: Color(0xFF22D3EE));
    return Container(
      color: Theme.of(context).scaffoldBackgroundColor,
      child: Column(
        children: [
          Stack(
            children: [
              Center(
                child: Padding(
                  padding: const EdgeInsets.only(top: 24, bottom: 12),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Text('Votre numéro de poste', style: titre),
                      ValueListenableBuilder<TextEditingValue>(
                        valueListenable: model.serverId,
                        builder: (context, v, _) => SelectableText(v.text,
                            style: const TextStyle(
                                fontSize: 52,
                                fontWeight: FontWeight.bold,
                                letterSpacing: 2)),
                      ),
                      const SizedBox(height: 16),
                      const Text('Votre mot de passe', style: titre),
                      Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          ValueListenableBuilder<TextEditingValue>(
                            valueListenable: model.serverPasswd,
                            builder: (context, v, _) => SelectableText(v.text,
                                style: const TextStyle(
                                    fontSize: 44,
                                    fontWeight: FontWeight.bold,
                                    letterSpacing: 2)),
                          ),
                          const SizedBox(width: 8),
                          IconButton(
                            tooltip: translate('Refresh Password'),
                            icon: const Icon(Icons.refresh,
                                color: Color(0xFFAAAAAA)),
                            onPressed: () => bind.mainUpdateTemporaryPassword(),
                          ),
                        ],
                      ),
                      const SizedBox(height: 6),
                      const Text(
                          'À communiquer uniquement à Léo — 07 80 52 14 45',
                          style: TextStyle(
                              fontSize: 13, color: Color(0xFF888888))),
                    ],
                  ),
                ),
              ),
              Positioned(top: 12, right: 12, child: buildPopupMenu(context)),
            ],
          ),
          const Divider(height: 1),
          Expanded(child: ConnectionPage()),
        ],
      ),
    );
  }""")

# 7. Demande de connexion : fenêtre au centre de l'écran et un seul gros bouton
#    « Donner le contrôle à distance à Léo » (accepte + droits élargis si besoin)
remplacer("flutter/lib/main.dart", "kConnectionManagerWindowSizeClosedChat, Alignment.topRight);",
          "kConnectionManagerWindowSizeClosedChat, Alignment.center);")
remplacer("flutter/lib/desktop/pages/server_page.dart", """        : buildUnAuthorized(context);
  }
""", """        : buildDemandeLeo(context);
  }

  Widget buildDemandeLeo(BuildContext context) {
    final model = Provider.of<ServerModel>(context);
    final eleverPossible = bind.cmCanElevate() &&
        model.showElevation &&
        client.type_() == ClientType.remote;
    final acceptPossible = model.approveMode != 'password';
    return Column(
      mainAxisAlignment: MainAxisAlignment.end,
      children: [
        if (acceptPossible)
          const Padding(
            padding: EdgeInsets.only(bottom: 8),
            child: Text(
              'Léo demande à prendre la main sur votre ordinateur',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 13),
            ),
          ),
        if (acceptPossible)
          SizedBox(
            width: double.infinity,
            height: 64,
            child: ElevatedButton.icon(
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.green[700],
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12)),
              ),
              icon: const Icon(Icons.support_agent, size: 26),
              label: const Text(
                'Donner le contrôle à distance à Léo',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
              onPressed: () => checkClickTime(client.id, () {
                handleAccept(context);
                if (eleverPossible) handleElevate(context);
                windowManager.minimize();
              }),
            ),
          ).marginSymmetric(horizontal: 4),
        TextButton(
          onPressed: handleDisconnect,
          child: const Text('Refuser', style: TextStyle(color: Colors.grey)),
        ),
      ],
    ).marginOnly(bottom: buttonBottomMargin);
  }
""")

# 8. Mise à jour automatique : au démarrage, compare son numéro avec version.txt publié sur GitHub
import os
VERSION_PHOENIX = os.environ.get("GITHUB_RUN_NUMBER", "0")
DEPOT_MAJ = "https://github.com/phoenixtore24-jpg/PhoenixDesk-/releases/download/phoenixdesk/"
module_maj = """import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_hbb/models/platform_model.dart';

const int kPhoenixVersion = __VERSION__;
const String _depot = '__DEPOT__';
bool _majVerifiee = false;

Future<String?> _lireTexte(String url) async {
  final client = HttpClient()..connectionTimeout = const Duration(seconds: 10);
  try {
    final req = await client.getUrl(Uri.parse(url));
    final res = await req.close();
    if (res.statusCode != 200) return null;
    return await res.transform(utf8.decoder).join();
  } catch (_) {
    return null;
  } finally {
    client.close();
  }
}

Future<bool> _telecharger(String url, File dest) async {
  final client = HttpClient()..connectionTimeout = const Duration(seconds: 15);
  try {
    final req = await client.getUrl(Uri.parse(url));
    final res = await req.close();
    if (res.statusCode != 200) return false;
    await res.pipe(dest.openWrite());
    return await dest.length() > 1000000;
  } catch (_) {
    return false;
  } finally {
    client.close();
  }
}

Future<void> verifierMajPhoenix(BuildContext context) async {
  if (_majVerifiee || !Platform.isWindows || kPhoenixVersion == 0) return;
  _majVerifiee = true;
  final dispo = int.tryParse((await _lireTexte('${_depot}version.txt'))?.trim() ?? '');
  if (dispo == null || dispo <= kPhoenixVersion) return;
  if (!context.mounted) return;
  showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => const _FenetreMaj());
}

class _FenetreMaj extends StatefulWidget {
  const _FenetreMaj();

  @override
  State<_FenetreMaj> createState() => _FenetreMajState();
}

class _FenetreMajState extends State<_FenetreMaj> {
  bool _enCours = false;
  String? _erreur;

  Future<void> _mettreAJour() async {
    setState(() {
      _enCours = true;
      _erreur = null;
    });
    final fichier =
        File('${Directory.systemTemp.path}\\\\PhoenixDesk-maj.exe');
    if (!await _telecharger('${_depot}PhoenixDesk.exe', fichier)) {
      setState(() {
        _enCours = false;
        _erreur = 'Le téléchargement a échoué. Réessayez plus tard.';
      });
      return;
    }
    final source = fichier.path.replaceAll("'", "''");
    final String script;
    if (bind.mainIsInstalled()) {
      script = "Start-Process -FilePath '$source' -ArgumentList '--silent-install' -Verb RunAs";
    } else {
      script = "Start-Sleep -Seconds 2; "
          "\\$bureau = [Environment]::GetFolderPath('Desktop'); "
          "\\$dest = Join-Path \\$bureau 'PhoenixDesk.exe'; "
          "try { Copy-Item '$source' \\$dest -Force -ErrorAction Stop } "
          "catch { \\$dest = Join-Path \\$bureau 'PhoenixDesk (nouveau).exe'; Copy-Item '$source' \\$dest -Force }; "
          "Start-Process -FilePath \\$dest";
    }
    await Process.start('powershell',
        ['-NoProfile', '-WindowStyle', 'Hidden', '-Command', script],
        mode: ProcessStartMode.detached);
    if (!bind.mainIsInstalled()) exit(0);
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Nouvelle version de Phoenix Desk'),
      content: SizedBox(
        width: 360,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
                'Une nouvelle version de Phoenix Desk est disponible. '
                'La mise à jour ne prend qu\\'une minute.'),
            if (bind.mainIsInstalled())
              const Padding(
                padding: EdgeInsets.only(top: 8),
                child: Text(
                    'Windows va vous demander une autorisation : cliquez sur « Oui ».',
                    style: TextStyle(fontSize: 13, color: Colors.grey)),
              ),
            if (_enCours)
              const Padding(
                padding: EdgeInsets.only(top: 16),
                child: LinearProgressIndicator(),
              ),
            if (_erreur != null)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Text(_erreur!, style: const TextStyle(color: Colors.red)),
              ),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: _enCours ? null : () => Navigator.of(context).pop(),
          child: const Text('Plus tard'),
        ),
        ElevatedButton(
          style: ElevatedButton.styleFrom(
              backgroundColor: Colors.green[700],
              foregroundColor: Colors.white),
          onPressed: _enCours ? null : _mettreAJour,
          child: const Text('Mettre à jour'),
        ),
      ],
    );
  }
}
""".replace("__VERSION__", VERSION_PHOENIX if VERSION_PHOENIX.isdigit() else "0").replace("__DEPOT__", DEPOT_MAJ)
(racine / "flutter/lib/phoenix_update.dart").write_text(module_maj, encoding="utf-8")
print(f"OK module de mise à jour (version {VERSION_PHOENIX})")
remplacer(hp, "import '../widgets/button.dart';\n",
          "import '../widgets/button.dart';\nimport 'package:flutter_hbb/phoenix_update.dart';\n")
remplacer(hp, """  void initState() {
    super.initState();
    _updateTimer = periodic_immediate(""", """  void initState() {
    super.initState();
    WidgetsBinding.instance
        .addPostFrameCallback((_) => verifierMajPhoenix(context));
    _updateTimer = periodic_immediate(""")

if erreurs:
    print("\n".join(erreurs))
    sys.exit(1)
print("Personnalisation Phoenix Desk terminée.")
