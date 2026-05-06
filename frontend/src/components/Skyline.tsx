"use client";
import { useEffect, useRef } from "react";

interface Building {
  x: number;
  w: number;
  h: number;
  color: string;
  windows: { wx: number; wy: number; on: boolean; flickerSpeed: number }[];
}

export default function Skyline() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animFrameRef = useRef<number>(0);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let W = window.innerWidth;
    let H = window.innerHeight;
    canvas.width = W;
    canvas.height = H;

    // Generate buildings
    const buildings: Building[] = [];
    let cx = -20;
    while (cx < W + 40) {
      const w = 30 + Math.random() * 80;
      const h = 120 + Math.random() * 350;
      const shade = 8 + Math.floor(Math.random() * 12);
      const color = `rgb(${shade}, ${shade + 3}, ${shade + 8})`;

      const windows: Building["windows"] = [];
      const cols = Math.floor(w / 14);
      const rows = Math.floor(h / 18);
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          windows.push({
            wx: 6 + c * 14,
            wy: 8 + r * 18,
            on: Math.random() > 0.4,
            flickerSpeed: 0.5 + Math.random() * 4,
          });
        }
      }

      buildings.push({ x: cx, w, h, color, windows });
      cx += w + 2 + Math.random() * 6;
    }

    // Stars
    const stars = Array.from({ length: 120 }, () => ({
      x: Math.random() * W,
      y: Math.random() * H * 0.45,
      r: 0.3 + Math.random() * 1.2,
      twinkle: Math.random() * Math.PI * 2,
      speed: 0.5 + Math.random() * 2,
    }));

    let t = 0;

    function draw() {
      if (!ctx) return;
      t += 0.016;
      ctx.clearRect(0, 0, W, H);

      // Sky gradient
      const skyGrad = ctx.createLinearGradient(0, 0, 0, H);
      skyGrad.addColorStop(0, "#020510");
      skyGrad.addColorStop(0.35, "#060d1f");
      skyGrad.addColorStop(0.6, "#0a1428");
      skyGrad.addColorStop(1, "#0d1a30");
      ctx.fillStyle = skyGrad;
      ctx.fillRect(0, 0, W, H);

      // Stars
      for (const s of stars) {
        const alpha = 0.3 + 0.4 * Math.sin(t * s.speed + s.twinkle);
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(200, 220, 255, ${alpha})`;
        ctx.fill();
      }

      // Distant glow (city ambient)
      const glowGrad = ctx.createRadialGradient(W * 0.5, H, 0, W * 0.5, H, H * 0.8);
      glowGrad.addColorStop(0, "rgba(0, 80, 140, 0.12)");
      glowGrad.addColorStop(0.5, "rgba(0, 40, 80, 0.06)");
      glowGrad.addColorStop(1, "transparent");
      ctx.fillStyle = glowGrad;
      ctx.fillRect(0, 0, W, H);

      // Buildings
      const baseY = H;
      for (const b of buildings) {
        // Building body
        ctx.fillStyle = b.color;
        ctx.fillRect(b.x, baseY - b.h, b.w, b.h);

        // Building edge highlight
        ctx.strokeStyle = "rgba(40, 50, 70, 0.3)";
        ctx.lineWidth = 0.5;
        ctx.strokeRect(b.x, baseY - b.h, b.w, b.h);

        // Rooftop antenna (tall buildings)
        if (b.h > 300) {
          ctx.strokeStyle = "rgba(100, 120, 150, 0.4)";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(b.x + b.w / 2, baseY - b.h);
          ctx.lineTo(b.x + b.w / 2, baseY - b.h - 25);
          ctx.stroke();

          // Blinking red light
          const blink = Math.sin(t * 2) > 0 ? 0.9 : 0.2;
          ctx.beginPath();
          ctx.arc(b.x + b.w / 2, baseY - b.h - 25, 2, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(255, 60, 60, ${blink})`;
          ctx.fill();
        }

        // Windows
        for (const win of b.windows) {
          if (!win.on) continue;
          const flicker = 0.15 + 0.35 * Math.sin(t * win.flickerSpeed + win.wx * 0.1);
          const warmth = Math.random() > 0.7;
          const r = warmth ? 255 : 200;
          const g = warmth ? 220 : 210;
          const b2 = warmth ? 140 : 255;
          ctx.fillStyle = `rgba(${r}, ${g}, ${b2}, ${flicker})`;
          ctx.fillRect(b.x + win.wx, baseY - b.h + win.wy, 8, 10);
        }
      }

      // Ground reflection / fog
      const fogGrad = ctx.createLinearGradient(0, H - 60, 0, H);
      fogGrad.addColorStop(0, "transparent");
      fogGrad.addColorStop(1, "rgba(0, 15, 35, 0.6)");
      ctx.fillStyle = fogGrad;
      ctx.fillRect(0, H - 60, W, 60);

      // Glass floor reflection overlay at bottom
      ctx.fillStyle = "rgba(0, 180, 255, 0.02)";
      ctx.fillRect(0, H - 20, W, 20);

      animFrameRef.current = requestAnimationFrame(draw);
    }

    draw();

    const handleResize = () => {
      W = window.innerWidth;
      H = window.innerHeight;
      canvas.width = W;
      canvas.height = H;
    };
    window.addEventListener("resize", handleResize);

    return () => {
      cancelAnimationFrame(animFrameRef.current);
      window.removeEventListener("resize", handleResize);
    };
  }, []);

  return (
    <div className="skyline-wrapper">
      <canvas ref={canvasRef} className="skyline-canvas" />
    </div>
  );
}
