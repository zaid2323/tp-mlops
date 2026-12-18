// Keep using the Material library bundled with Flutter for this lab.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import 'config.dart';
import 'service_fraude.dart';

void main() => runApp(
  MaterialApp(
    title: 'Contrôle de fraude',
    theme: ThemeData(colorSchemeSeed: const Color(0xff14645e)),
    home: const EcranVerification(),
  ),
);

class EcranVerification extends StatefulWidget {
  const EcranVerification({super.key});
  @override
  State<EcranVerification> createState() => _EcranVerificationState();
}

class _EcranVerificationState extends State<EcranVerification> {
  final _montant = TextEditingController(text: '1800');
  final _anciennete = TextEditingController(text: '30');
  final _frequence = TextEditingController(text: '4');
  final _cle = TextEditingController();
  final _client = http.Client();
  bool _nuit = true;
  bool _occupe = false;
  Prediction? _resultat;
  String? _erreur;

  @override
  void dispose() {
    _montant.dispose();
    _anciennete.dispose();
    _frequence.dispose();
    _cle.dispose();
    _client.close();
    super.dispose();
  }

  Future<void> _verifier() async {
    final montant = double.tryParse(_montant.text.trim().replaceAll(',', '.'));
    final anciennete = int.tryParse(_anciennete.text.trim());
    final frequence = int.tryParse(_frequence.text.trim());
    if (montant == null ||
        !montant.isFinite ||
        anciennete == null ||
        frequence == null) {
      setState(() {
        _resultat = null;
        _erreur = 'Données saisies invalides.';
      });
      return;
    }
    setState(() {
      _occupe = true;
      _resultat = null;
      _erreur = null;
    });
    try {
      final resultat = await predire(_client, adresseApi, _cle.text.trim(), {
        'montant': montant,
        'anciennete': anciennete,
        'freq_24h': frequence,
        'nuit': _nuit ? 1 : 0,
      });
      if (mounted) setState(() => _resultat = resultat);
    } on ErreurPrediction catch (erreur) {
      if (mounted) setState(() => _erreur = erreur.message);
    } finally {
      if (mounted) setState(() => _occupe = false);
    }
  }

  Widget _champ(String label, TextEditingController controleur) => Padding(
    padding: const EdgeInsets.only(bottom: 14),
    child: TextField(
      controller: controleur,
      enabled: !_occupe,
      keyboardType: const TextInputType.numberWithOptions(
        decimal: true,
        signed: true,
      ),
      decoration: InputDecoration(
        labelText: label,
        border: const OutlineInputBorder(),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Contrôle de fraude')),
    body: Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 480),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _champ('Montant (MAD)', _montant),
              _champ('Ancienneté (mois)', _anciennete),
              _champ('Opérations sur 24 h', _frequence),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const Text('Opération de nuit'),
                value: _nuit,
                onChanged: _occupe
                    ? null
                    : (value) => setState(() => _nuit = value),
              ),
              TextField(
                controller: _cle,
                enabled: !_occupe,
                obscureText: true,
                decoration: const InputDecoration(
                  labelText: 'Clé API du TP',
                  border: OutlineInputBorder(),
                ),
              ),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: _occupe ? null : _verifier,
                child: const Text('Vérifier'),
              ),
              if (_occupe)
                const Center(
                  child: Padding(
                    padding: EdgeInsets.all(16),
                    child: CircularProgressIndicator(),
                  ),
                ),
              if (_erreur case final erreur?)
                Semantics(
                  liveRegion: true,
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: Text(
                      erreur,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.error,
                      ),
                    ),
                  ),
                ),
              if (_resultat case final resultat?)
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          resultat.fraude
                              ? 'Fraude probable'
                              : 'Fraude peu probable',
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        Text(
                          'Probabilité de fraude ${resultat.probabilite.toStringAsFixed(4)}',
                        ),
                        Text('Modèle ${resultat.version}'),
                        SelectableText('Référence ${resultat.reference}'),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    ),
  );
}
