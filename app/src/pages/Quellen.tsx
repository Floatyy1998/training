import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { credited, SOURCES } from '../lib/aerial';
import { weltdatei } from '../welt/weltquelle';
import data from '../lib/quellen.json';

const A = ({ href, children }: { href: string; children: React.ReactNode }) => <a href={href} target="_blank" rel="noreferrer">{children}</a>;
const BY = 'https://creativecommons.org/licenses/by/4.0/';
// Wortlaut aus https://github.com/tilezen/joerd/blob/master/docs/attribution.md ("Mapzen's hosted service"), so vorgeschrieben
const TERRAIN = ['Mapzen',
  'ArcticDEM terrain data DEM(s) were created from DigitalGlobe, Inc., imagery and funded under National Science Foundation awards 1043681, 1559691, and 1542736',
  'Australia terrain data © Commonwealth of Australia (Geoscience Australia) 2017',
  'Austria terrain data © offene Daten Österreichs – Digitales Geländemodell (DGM) Österreich',
  'Canada terrain data contains information licensed under the Open Government Licence – Canada',
  'Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers',
  'Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration',
  'Mexico terrain data source: INEGI, Continental relief, 2016',
  'New Zealand terrain data Copyright 2011 Crown copyright (c) Land Information New Zealand and the New Zealand Government (All rights reserved)',
  'Norway terrain data © Kartverket',
  'United Kingdom terrain data © Environment Agency copyright and/or database right 2015. All rights reserved',
  'United States 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey'];
const aerial = [...SOURCES].sort((a, b) => a.land.localeCompare(b.land, 'de'));

export const Quellen = () => {
  const { hash } = useLocation();
  // Die Seite wird nachgeladen: zum Abschnitt erst springen, wenn sie da ist
  useEffect(() => { if (hash) document.getElementById(hash.slice(1))?.scrollIntoView(); }, [hash]);
  return <main className="page narrow text quellen"><h1>Quellen und Lizenzen</h1>
    <p>Rampe nutzt offene Karten, Bilder, Modelle und Programme. Hier steht, von wem sie sind und unter welcher Lizenz.</p>

    <h2 id="karten">Karten</h2>
    <p>Karten, Straßen und Gebäude: © <A href="https://www.openstreetmap.org/copyright">OpenStreetMap-Mitwirkende</A> (ODbL). Kartenkacheln und Kartenstile: <A href="https://openfreemap.org">OpenFreeMap</A> © <A href="https://openmaptiles.org">OpenMapTiles</A>.</p>
    <p>Fehlende Häuser in der 3D-Welt: <A href="https://overturemaps.org">Overture Maps Foundation</A> (ODbL), darin Daten von OpenStreetMap, Microsoft, Google Open Buildings und Esri.</p>

    <h2 id="gelaende">Gelände</h2>
    <p>Höhendaten aus den <A href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Terrain Tiles auf AWS</A>. Die Anbieter schreiben diesen Wortlaut vor:</p>
    <ul lang="en">{TERRAIN.map(t => <li key={t}>{t}</li>)}</ul>
    <p>Felsen der Bastei aus dem Geländemodell <A href="https://www.geodaten.sachsen.de/batch-download-4719.html">DGM1</A>: © GeoSN, <A href="https://www.govdata.de/dl-de/by-2-0">Datenlizenz Deutschland – Namensnennung – Version 2.0</A>, bearbeitet.</p>
    <p>Klimazonen für die Wahl der Pflanzen: <A href="https://www.envidat.ch/dataset/chelsa-climatologies">CHELSA V2.1</A> (Köppen-Geiger-Klassen 1981 bis 2010), gemeinfrei (CC0), von uns vereinfacht.</p>

    <h2 id="luftbilder">Luftbilder</h2>
    <p>Satellitenbild (von uns farblich angepasst und zugeschnitten): EOxCloudless <A href="https://cloudless.eox.at">https://cloudless.eox.at</A> by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 &amp; 2017), <A href={BY}>CC BY 4.0</A>.</p>
    <p>Luftbilder der Vermessungsämter und Städte, von uns zugeschnitten, zusammengesetzt und im Farbton angepasst:</p>
    <ul>{aerial.map(s => { const c = credited(s); return <li key={s.id}>{s.land}: {c.before}<A href={c.link}>{c.lic}</A>, bearbeitet{s.id === 'tor' && <>. <span lang="en">Contains information licensed under the Open Government Licence – Toronto.</span></>}</li>; })}</ul>
    <p>Straßenansicht beim Training: Google Street View, mit den Hinweisen von Google im Bild. Wo Google keine Bilder hat: Fotos von <A href="https://www.mapillary.com">Mapillary</A>, <A href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</A>.</p>

    <h2 id="modelle">3D-Modelle und Bilder</h2>
    <ul>{data.ccby.map(m => <li key={m.link}>„<A href={m.link}>{m.title}</A>“ von {m.author}, <A href={m.licenceLink}>{m.licence}</A>, von uns verändert (Hund der 3D-Welt).</li>)}</ul>
    <p>Figuren und Bewegungen: <A href="https://github.com/microsoft/Microsoft-Rocketbox">Microsoft Rocketbox</A>, Copyright (c) 2020 Microsoft, <A href={weltdatei('models/rocketbox-LICENSE.txt')}>MIT-Lizenz</A>.</p>
    <p>Gemeinfreie Vorlagen (CC0, Namensnennung nicht nötig, wir nennen sie gern): Himmel, Oberflächen und Modelle von <A href="https://polyhaven.com">Poly Haven</A> und <A href="https://ambientcg.com">ambientCG</A>, Abguss-Scans des <A href="https://www.smk.dk">Statens Museum for Kunst</A> und Fotos aus <A href="https://commons.wikimedia.org">Wikimedia Commons</A>.</p>

    <h2 id="schriften">Schriften</h2>
    <p>Die Schrift der Seite ist Sofia Sans. Die anderen stehen nur als Bild auf Schildern und Fassaden der 3D-Welt.</p>
    <p><A href="https://openfontlicense.org">SIL Open Font License 1.1</A>: {data.fonts.ofl.join(', ')}.</p>
    <p><A href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</A>: {data.fonts.apache.join(', ')}.</p>
    <p>Bitstream-Vera-Lizenz: {data.fonts.bitstream.join(', ')}.</p>

    <h2 id="programme">Programm-Bibliotheken</h2>
    <p><a href="/lizenzen.txt" target="_blank">Lizenztexte der verwendeten Bibliotheken</a></p>
  </main>;
};
