import 'package:flutter/foundation.dart';

String get adresseApi {
  const explicite = String.fromEnvironment('API_URL');
  if (explicite.isNotEmpty) return explicite;
  return !kIsWeb && defaultTargetPlatform == TargetPlatform.android
      ? 'http://10.0.2.2:8000'
      : 'http://localhost:8000';
}
