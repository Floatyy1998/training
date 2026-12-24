import { initializeApp } from 'firebase/app';
import { getAuth } from 'firebase/auth';
import { initializeFirestore, persistentLocalCache, persistentMultipleTabManager } from 'firebase/firestore';
// Öffentliche Kennung der Web-App, kein Geheimnis. Den Schutz übernehmen die Regeln in firestore.rules
const app = initializeApp({
  projectId: 'rampe-training', appId: '1:176811304357:web:75056f21dc6d0b0baab44c', apiKey: 'AIzaSyBzyB-22iXKN7JdBphnotjj9yIvIPqfIuI',
  authDomain: 'rampe-training.firebaseapp.com', storageBucket: 'rampe-training.firebasestorage.app', messagingSenderId: '176811304357',
});
export const auth = getAuth(app); auth.languageCode = 'de';
export const db = initializeFirestore(app, { localCache: persistentLocalCache({ tabManager: persistentMultipleTabManager() }) });
