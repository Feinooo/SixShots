using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class Vig {
	public static Bitmap Resize(Bitmap src, RectangleF r, int w, int h) {
		var b = new Bitmap(w, h, PixelFormat.Format32bppArgb);
		using (var g = Graphics.FromImage(b)) {
			g.InterpolationMode = InterpolationMode.HighQualityBicubic;
			g.PixelOffsetMode = PixelOffsetMode.HighQuality;
			g.CompositingQuality = CompositingQuality.HighQuality;
			g.SmoothingMode = SmoothingMode.HighQuality;
			using (var ia = new ImageAttributes()) {
				ia.SetWrapMode(WrapMode.TileFlipXY);
				g.DrawImage(src, new Rectangle(0, 0, w, h), r.X, r.Y, r.Width, r.Height, GraphicsUnit.Pixel, ia);
			}
		}
		return b;
	}
	static byte[] Get(Bitmap b, out int stride) {
		var d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
		stride = d.Stride; var a = new byte[stride * b.Height];
		Marshal.Copy(d.Scan0, a, 0, a.Length); b.UnlockBits(d); return a;
	}
	static void Put(Bitmap b, byte[] a) {
		var d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
		Marshal.Copy(a, 0, d.Scan0, a.Length); b.UnlockBits(d);
	}
	public static Bitmap Blur(Bitmap src, int f) {
		var s = Resize(src, new RectangleF(0, 0, src.Width, src.Height), Math.Max(1, src.Width / f), Math.Max(1, src.Height / f));
		var b = Resize(s, new RectangleF(0, 0, s.Width, s.Height), src.Width, src.Height);
		s.Dispose(); return b;
	}
	// netteté (masque flou) : image + k * (image - floue)
	public static void Sharpen(Bitmap b, double k, int f) {
		var bl = Blur(b, f); int s1, s2; var o = Get(b, out s1); var m = Get(bl, out s2); bl.Dispose();
		for (int i = 0; i < o.Length; i++) {
			if ((i & 3) == 3) continue;
			double v = o[i] + k * (o[i] - m[i]);
			o[i] = (byte)Math.Max(0, Math.Min(255, Math.Round(v)));
		}
		Put(b, o);
	}
	// fondu en transparence en haut et en bas
	public static void Feather(Bitmap b, int px) {
		int s; var o = Get(b, out s);
		for (int y = 0; y < b.Height; y++) {
			int dist = Math.Min(y, b.Height - 1 - y);
			if (dist >= px) continue;
			double a = (double)dist / px; a = a * a * (3 - 2 * a);
			for (int x = 0; x < b.Width; x++) { int i = y * s + 4 * x + 3; o[i] = (byte)(o[i] * a); }
		}
		Put(b, o);
	}
	// vignette 16:9 : la zone (x0, y0, w, h) de la planche, étirée en hauteur de « etire » au plus ; ce qui manque
	// en haut et en bas est rempli par l'image floue (fondu)
	public static string Vignette(string src, float x0, float y0, float w, float h, double etireMax, int W, int H, string dest) {
		var planche = new Bitmap(src);
		var r = new RectangleF(x0, y0, w, h);
		double hVoulu = w * H / (double)W;
		double etire = Math.Min(etireMax, hVoulu / h);
		int fh = (int)Math.Round(W * h * etire / w);
		if (fh > H) fh = H;
		var sortie = new Bitmap(W, H, PixelFormat.Format32bppArgb);
		var fg = Resize(planche, r, W, fh);
		Sharpen(fg, 0.6, 3);
		int haut = (H - fh) / 2;
		if (fh < H) {
			// bandes : la couleur du bord de l'image prolongée (moyenne des 24 premières/dernières lignes, adoucie en
			// largeur), un peu assombrie vers l'extérieur ; puis l'image posée par-dessus avec un fondu
			int sf; var f = Get(fg, out sf);
			int sb; var o = Get(sortie, out sb);
			int k = 24, rayon = 90;
			for (int cote = 0; cote < 2; cote++) {
				var moy = new double[W, 3];
				for (int x = 0; x < W; x++) for (int c = 0; c < 3; c++) {
					double s = 0;
					for (int j = 0; j < k; j++) { int y = cote == 0 ? j : fh - 1 - j; s += f[y * sf + 4 * x + c]; }
					moy[x, c] = s / k;
				}
				var lisse = new double[W, 3];
				for (int x = 0; x < W; x++) for (int c = 0; c < 3; c++) {
					double s = 0; int n = 0;
					for (int d = -rayon; d <= rayon; d += 3) { int xx = Math.Max(0, Math.Min(W - 1, x + d)); s += moy[xx, c]; n++; }
					lisse[x, c] = s / n;
				}
				int ya = cote == 0 ? 0 : H / 2, yb = cote == 0 ? H / 2 : H;
				for (int y = ya; y < yb; y++) {
					int horsImage = cote == 0 ? haut - y : y - (haut + fh - 1);
					double sombre = horsImage > 0 ? 1 - 0.35 * horsImage / (double)Math.Max(1, haut) : 1;
					for (int x = 0; x < W; x++) {
						int i = y * sb + 4 * x;
						o[i] = (byte)(lisse[x, 0] * sombre); o[i + 1] = (byte)(lisse[x, 1] * sombre); o[i + 2] = (byte)(lisse[x, 2] * sombre); o[i + 3] = 255;
					}
				}
			}
			Put(sortie, o);
			Feather(fg, Math.Min(36, haut + 8));
		}
		using (var g = Graphics.FromImage(sortie)) {
			g.CompositingQuality = CompositingQuality.HighQuality;
			g.DrawImage(fg, 0, haut, W, fh);
		}
		fg.Dispose(); planche.Dispose();
		sortie.Save(dest, ImageFormat.Png); sortie.Dispose();
		return string.Format("{0} : étirement {1:0.000}, image {2} px de haut sur {3}", dest, etire, fh, H);
	}
	// icône carrée : la zone (x0, y0, w, h) ramenée à C x C (w > h = léger resserrement horizontal)
	public static string Icone(string src, float x0, float y0, float w, float h, int C, string dest) {
		var planche = new Bitmap(src);
		var b = Resize(planche, new RectangleF(x0, y0, w, h), C, C);
		Sharpen(b, 0.4, 3);
		b.Save(dest, ImageFormat.Png); b.Dispose(); planche.Dispose();
		return string.Format("{0} : resserrement {1:0.000}", dest, h / w);
	}
}
