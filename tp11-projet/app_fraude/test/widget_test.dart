import 'package:app_fraude/main.dart';
// Keep using the Material library bundled with Flutter for this lab.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('État initial, puis erreur de saisie', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: EcranVerification()));
    expect(find.text('Contrôle de fraude'), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsNothing);
    await tester.enterText(find.byType(TextField).first, '');
    await tester.ensureVisible(find.text('Vérifier'));
    await tester.tap(find.text('Vérifier'));
    await tester.pump();
    expect(find.text('Données saisies invalides.'), findsOneWidget);
  });
}
