import '@fontsource-variable/sofia-sans';
import '@fontsource-variable/sofia-sans-condensed';
import './styles.css';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { App } from './App';
import { watchUpdates } from './components/Update';
watchUpdates();
createRoot(document.getElementById('root')!).render(<BrowserRouter><App /></BrowserRouter>);
