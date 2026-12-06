"use client";
import { useEffect, useRef } from "react";
import "leaflet/dist/leaflet.css";
import { MarketLocation } from "@/lib/digital-mandi";
export default function MarketMap({ markets }: { markets: MarketLocation[] }) {
  const element = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let disposed = false; let cleanup: (() => void) | undefined;
    import("leaflet").then(L => {
      if (disposed || !element.current) return;
      const located = markets.filter(m => Number.isFinite(m.latitude) && Number.isFinite(m.longitude));
      if (!located.length) return;
      const map = L.map(element.current, { scrollWheelZoom: false });
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors', maxZoom: 18 }).addTo(map);
      const bounds: [number, number][] = [];
      located.forEach(m => { const point: [number, number] = [m.latitude!, m.longitude!]; bounds.push(point);
        const label = document.createElement("div"); label.textContent = `${m.market_center || m.market || m.name}, ${m.district}, ${m.state}`;
        L.circleMarker(point, { radius: 8, color: "#065f46", fillColor: "#10b981", fillOpacity: .9, weight: 2 }).addTo(map).bindPopup(label);
      });
      map.fitBounds(bounds, { padding: [30, 30], maxZoom: 12 }); cleanup = () => map.remove();
    });
    return () => { disposed = true; cleanup?.(); };
  }, [markets]);
  return <div ref={element} className="dm-map" role="region" aria-label="Map of markets with sourced coordinates" />;
}
