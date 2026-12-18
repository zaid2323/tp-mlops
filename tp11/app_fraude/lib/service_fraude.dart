import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

class ErreurPrediction implements Exception {
  const ErreurPrediction(this.message);
  final String message;
}

class Prediction {
  const Prediction(this.fraude, this.probabilite, this.version, this.reference);
  final bool fraude;
  final double probabilite;
  final String version;
  final String reference;
}

Future<Prediction> predire(
  http.Client client,
  String adresse,
  String cle,
  Map<String, Object> transaction, {
  Duration delai = const Duration(seconds: 8),
}) async {
  try {
    final reponse = await client
        .post(
          Uri.parse('$adresse/v1/predict'),
          headers: {'Content-Type': 'application/json', 'X-API-Key': cle},
          body: jsonEncode(transaction),
        )
        .timeout(delai);
    switch (reponse.statusCode) {
      case 200:
        final data = jsonDecode(reponse.body);
        return Prediction(
          data['fraude'] as bool,
          (data['probabilite'] as num).toDouble(),
          data['version_modele'] as String,
          data['id_requete'] as String,
        );
      case 401:
        throw const ErreurPrediction('Application non autorisée.');
      case 422:
        throw const ErreurPrediction('Données saisies invalides.');
      case 429:
        throw const ErreurPrediction(
          'Trop de demandes. Réessayez dans une minute.',
        );
      default:
        throw const ErreurPrediction('Service de prédiction indisponible.');
    }
  } on TimeoutException {
    throw const ErreurPrediction('Le service ne répond pas, réessayez.');
  } on http.ClientException {
    throw const ErreurPrediction('Pas de connexion au service.');
  } on FormatException {
    throw const ErreurPrediction('Réponse du service invalide.');
  } on TypeError {
    throw const ErreurPrediction('Réponse du service invalide.');
  }
}
