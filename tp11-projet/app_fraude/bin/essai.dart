import 'dart:io';

import 'package:http/http.dart' as http;
import 'package:app_fraude/service_fraude.dart';

Future<void> main() async {
  final adresse = Platform.environment['API_URL'] ?? 'http://127.0.0.1:8000';
  final cle = Platform.environment['API_KEY'];
  if (cle == null || cle.isEmpty) {
    stderr.writeln(
      'Chargez la variable API_KEY du TP avant de lancer cet essai.',
    );
    exitCode = 1;
    return;
  }
  final client = http.Client();
  try {
    final resultat = await predire(client, adresse, cle, {
      'montant': 1800,
      'anciennete': 30,
      'freq_24h': 4,
      'nuit': 1,
    });
    stdout.writeln(
      'Probabilit\u00e9 ${resultat.probabilite} \u2014 r\u00e9f\u00e9rence ${resultat.reference}',
    );
  } on ErreurPrediction catch (erreur) {
    stderr.writeln(erreur.message);
    exitCode = 1;
  } finally {
    client.close();
  }
}
