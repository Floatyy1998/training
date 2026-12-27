import { NavLink } from 'react-router-dom';
/** Umschalter zwischen Plan und Auswertung */
export const PlanNav = ({ demo }: { demo: boolean }) => <nav className="seg plannav" aria-label="Plan und Auswertung"><NavLink end to={'/plan' + (demo ? '?beispiel' : '')}>Plan</NavLink><NavLink to={'/plan/auswertung' + (demo ? '?beispiel' : '')}>Auswertung</NavLink></nav>;
