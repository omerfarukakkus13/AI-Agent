// src/firebase.js
import { initializeApp } from "firebase/app";
import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
  apiKey: "AIzaSyANuZlmc8-N0wLe4MI47aD_Nax14VjlcT4",
  authDomain: "se4458-ai-agent-4a614.firebaseapp.com",
  projectId: "se4458-ai-agent-4a614",
  storageBucket: "se4458-ai-agent-4a614.firebasestorage.app",
  messagingSenderId: "127567295499",
  appId: "1:127567295499:web:43dfe5336e85c5ae14c30e",
  measurementId: "G-QGB1JWTRSM"
};

const app = initializeApp(firebaseConfig);
export const db = getFirestore(app); // Firestore'u diğer dosyalarda kullanabilmek için export ediyoruz.