import 'package:app_fraude/service_fraude.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

void main() {
  const url = 'http://localhost:8000';
  const donnees = {'montant': 1800, 'anciennete': 30, 'freq_24h': 4, 'nuit': 1};

  test('Prédiction et référence', () async {
    final client = MockClient((requete) async {
      expect(requete.url.path, '/v1/predict');
      expect(requete.headers['x-api-key'], 'test');
      return http.Response(
        '{"fraude":true,"probabilite":0.6738,"version_modele":"1.0.0","id_requete":"test-ref"}',
        200,
      );
    });
    addTearDown(client.close);
    final resultat = await predire(client, url, 'test', donnees);
    expect(resultat.probabilite, 0.6738);
    expect(resultat.reference, 'test-ref');
  });

  for (final exemple in {
    401: 'Application non autorisée.',
    422: 'Données saisies invalides.',
    429: 'Trop de demandes. Réessayez dans une minute.',
  }.entries) {
    test('Réponse ${exemple.key}', () async {
      final client = MockClient((_) async => http.Response('{}', exemple.key));
      addTearDown(client.close);
      await expectLater(
        predire(client, url, 'test', donnees),
        throwsA(
          isA<ErreurPrediction>().having(
            (e) => e.message,
            'message',
            exemple.value,
          ),
        ),
      );
    });
  }

  test('Pas de connexion', () async {
    final client = MockClient(
      (_) async => throw http.ClientException('hors ligne'),
    );
    addTearDown(client.close);
    await expectLater(
      predire(client, url, 'test', donnees),
      throwsA(
        isA<ErreurPrediction>().having(
          (e) => e.message,
          'message',
          'Pas de connexion au service.',
        ),
      ),
    );
  });

  test('Délai dépassé', () async {
    final client = MockClient((_) async {
      await Future<void>.delayed(const Duration(milliseconds: 30));
      return http.Response('{}', 200);
    });
    addTearDown(client.close);
    await expectLater(
      predire(
        client,
        url,
        'test',
        donnees,
        delai: const Duration(milliseconds: 1),
      ),
      throwsA(
        isA<ErreurPrediction>().having(
          (e) => e.message,
          'message',
          'Le service ne répond pas, réessayez.',
        ),
      ),
    );
  });
}
