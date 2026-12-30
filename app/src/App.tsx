import { lazy, Suspense, useLayoutEffect } from 'react';
import { Link, NavLink, Navigate, Route, Routes, useLocation, useNavigationType } from 'react-router-dom';
import { account } from './lib/data';
import { session } from './lib/session';
import { useStore } from './lib/store';
import { Avatar, Icon, Mark } from './components/ui';
import { Bell } from './components/Bell';
import { Boundary } from './components/Update';
import { Landing } from './pages/Landing';
import { Auth } from './pages/Auth';
import { Home } from './pages/Home';
const Ride = lazy(() => import('./pages/Ride').then(m => ({ default: m.Ride })));
const RoutesPage = lazy(() => import('./pages/Routes').then(m => ({ default: m.RoutesPage })));
const RoutePage = lazy(() => import('./pages/RoutePage').then(m => ({ default: m.RoutePage })));
const Workouts = lazy(() => import('./pages/Workouts').then(m => ({ default: m.Workouts })));
const Category = lazy(() => import('./pages/Workouts').then(m => ({ default: m.Category })));
const UnitPage = lazy(() => import('./pages/Workouts').then(m => ({ default: m.UnitPage })));
const Zones = lazy(() => import('./pages/Zones').then(m => ({ default: m.Zones })));
const Create = lazy(() => import('./pages/Create').then(m => ({ default: m.Create })));
const Coach = lazy(() => import('./pages/Coach').then(m => ({ default: m.Coach })));
const Stats = lazy(() => import('./pages/Stats').then(m => ({ default: m.Stats })));
const CoachNew = lazy(() => import('./pages/CoachNew').then(m => ({ default: m.CoachNew })));
const Friends = lazy(() => import('./pages/Friends').then(m => ({ default: m.Friends })));
const Athlete = lazy(() => import('./pages/Athlete').then(m => ({ default: m.Athlete })));
const ActivityPage = lazy(() => import('./pages/ActivityPage').then(m => ({ default: m.ActivityPage })));
const LivePage = lazy(() => import('./pages/LivePage').then(m => ({ default: m.LivePage })));
const Screen = lazy(() => import('./pages/Screen').then(m => ({ default: m.Screen })));
const SettingsPage = lazy(() => import('./pages/SettingsPage').then(m => ({ default: m.SettingsPage })));
const Guide = lazy(() => import('./pages/Guide').then(m => ({ default: m.Guide })));
const Privacy = lazy(() => import('./pages/Privacy').then(m => ({ default: m.Privacy })));
const Quellen = lazy(() => import('./pages/Quellen').then(m => ({ default: m.Quellen })));

const places = new Map<string, number>();
export function App() {
  const a = useStore(account), s = useStore(session), loc = useLocation(), how = useNavigationType();
  // Zurück führt an dieselbe Stelle der Seite, ein neuer Klick nach oben. Layout-Effekt: Sonst merkt sich die alte Seite noch das 0, wenn die neue kürzer ist
  useLayoutEffect(() => {
    history.scrollRestoration = 'manual'; const want = how === 'POP' ? places.get(loc.key) ?? 0 : 0; let raf = 0, on = true; const until = performance.now() + 2000;
    const stop = () => { on = false; cancelAnimationFrame(raf); }, note = () => { if (!on) places.set(loc.key, scrollY); };
    const go = () => { scrollTo(0, want); if (Math.abs(scrollY - want) < 2 || performance.now() > until) stop(); else raf = requestAnimationFrame(go); }; go();
    const ev = ['wheel', 'touchstart', 'keydown', 'pointerdown'] as const; ev.forEach(e => addEventListener(e, stop, { passive: true })); addEventListener('scroll', note, { passive: true });
    return () => { stop(); ev.forEach(e => removeEventListener(e, stop)); removeEventListener('scroll', note); };
  }, [loc.key]);
  const riding = s.status !== 'idle' && loc.pathname === '/fahren';
  if (!a.ready) return <div className="splash"><Mark /></div>;
  const need = (el: React.ReactNode) => a.user ? el : <Navigate to="/anmelden" replace state={{ to: loc.pathname }} />;
  if (a.user && !a.profile) return <Auth finish />;
  const bare = loc.pathname === '/' && !a.user;
  return <>
    {!riding && <header className={'top' + (bare ? ' bare' : '')}>
      <Link to="/" className="brand" aria-label="Rampe, Startseite"><Mark /><span>Rampe</span></Link>
      <nav className="main" aria-label="Hauptmenü">
        {a.user && <NavLink to="/" end><Icon n="home" /><span>Start</span></NavLink>}
        <NavLink to="/strecken"><Icon n="route" /><span>Strecken</span></NavLink>
        <NavLink to="/fahren" className="go"><Icon n="go" /><span>{s.status !== 'idle' ? 'Läuft' : 'Losfahren'}</span></NavLink>
        <NavLink to="/trainings"><Icon n="bars" /><span>Trainings</span></NavLink>
        <NavLink to="/plan"><Icon n="plan" /><span>Plan</span></NavLink>
        {a.user && <NavLink to="/freunde"><Icon n="friends" /><span>Freunde</span>{a.requests.length > 0 && <b className="badge">{a.requests.length}</b>}</NavLink>}
      </nav>
      <div className="me">
        {a.liveNow.length > 0 && <Link to="/live" className="livepill"><i />{a.liveNow.length} live</Link>}
        {a.user && <Bell />}
        {a.user ? <Link to={'/sportler/' + a.uid} aria-label="Dein Profil"><Avatar p={a.profile!} /></Link> : <Link to="/anmelden" className="btn small">Anmelden</Link>}
      </div>
    </header>}
    <Boundary key={loc.pathname}><Suspense fallback={<div className="wait" role="status">Lädt</div>}>
      <Routes>
        <Route path="/" element={a.user ? <Home /> : <Landing />} />
        <Route path="/anmelden" element={a.user ? <Navigate to={(loc.state as { to?: string } | null)?.to ?? '/'} replace /> : <Auth />} />
        <Route path="/fahren" element={<Ride />} />
        <Route path="/strecken" element={<RoutesPage />} />
        <Route path="/strecken/:key" element={<RoutePage />} />
        <Route path="/trainings" element={<Workouts />} />
        <Route path="/trainings/zonen" element={<Zones />} />
        <Route path="/trainings/eigenes" element={<Create />} />
        <Route path="/trainings/:cat" element={<Category />} />
        <Route path="/trainings/:cat/:id" element={<UnitPage />} />
        <Route path="/plan" element={<Coach />} />
        <Route path="/plan/auswertung" element={<Stats />} />
        <Route path="/plan/neu" element={<CoachNew />} />
        <Route path="/freunde" element={need(<Friends />)} />
        <Route path="/live" element={need(<LivePage />)} />
        <Route path="/bildschirm" element={need(<Screen />)} />
        <Route path="/sportler/:uid" element={need(<Athlete />)} />
        <Route path="/sportler/:uid/:id" element={need(<ActivityPage />)} />
        <Route path="/einstellungen" element={<SettingsPage />} />
        <Route path="/kurzbefehle" element={<Guide />} />
        <Route path="/datenschutz" element={<Privacy />} />
        <Route path="/quellen" element={<Quellen />} />
        <Route path="*" element={<main className="page"><h1>Hier ist kein Weg.</h1><p>Die Seite gibt es nicht. <Link to="/">Zur Startseite</Link></p></main>} />
      </Routes>
    </Suspense></Boundary>
    {!riding && <footer className="foot"><span>Karten: OpenFreeMap, © OpenStreetMap-Mitwirkende</span><Link to="/datenschutz">Datenschutz</Link><Link to="/quellen">Quellen</Link><a href="https://konrad-dinges.de/impressum">Impressum</a></footer>}
  </>;
}
