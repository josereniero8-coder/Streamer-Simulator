package com.simuladordestreamer.juego;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import org.json.JSONException;
import org.json.JSONObject;

/** Muestra el juego a pantalla completa. Todo sale de los archivos de la app: no usa internet. */
public class Juego extends Activity {
    // dominio reservado por Android para contenido local; nunca sale a la red
    private static final String SITIO = "appassets.androidplatform.net", INICIO = "https://" + SITIO + "/index.html";
    private WebView web;
    private boolean enAjustes;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        // 60 cuadros parejos: en pantallas de 90 o 120 Hz el ritmo queda estable y el teléfono se calienta menos
        WindowManager.LayoutParams a = getWindow().getAttributes();
        a.preferredRefreshRate = 60f;
        getWindow().setAttributes(a);
        abre();
    }

    private void abre() {
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(0x16, 0x33, 0x9a));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        web.addJavascriptInterface(new Puente(), "AVISO");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return archivo(r.getUrl()); }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !SITIO.equals(r.getUrl().getHost()); }
            // si Android cierra el dibujo por falta de memoria, el juego vuelve a abrirse con la partida guardada
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                if (v == web) { web = null; v.destroy(); if (!isFinishing()) abre(); }
                return true;
            }
        });
        setContentView(web);
        completa();
        web.loadUrl(INICIO);
    }

    private WebResourceResponse archivo(Uri u) {
        if ("blob".equals(u.getScheme()) || "data".equals(u.getScheme())) return null;
        String p = u.getPath();
        if (SITIO.equals(u.getHost()) && p != null && p.length() > 1) try {
            String n = p.substring(1), e = n.substring(n.lastIndexOf('.') + 1), t = tipo(e);
            Map<String, String> h = new HashMap<>();
            h.put("Cache-Control", "no-cache");
            return new WebResourceResponse(t, t.startsWith("text/") ? "utf-8" : null, 200, "OK", h, getAssets().open(n));
        } catch (IOException x) { /* no existe: 404 */ }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<>(), new ByteArrayInputStream(new byte[0]));
    }

    private static String tipo(String e) {
        switch (e) {
            case "html": return "text/html";
            case "js": return "text/javascript";
            case "json": return "application/json";
            case "webp": return "image/webp";
            case "png": return "image/png";
            case "woff2": return "font/woff2";
            case "glb": return "model/gltf-binary";
            default: return "application/octet-stream";
        }
    }

    @SuppressWarnings("deprecation")
    private void completa() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getDecorView().getWindowInsetsController();
            if (c != null) {
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        } else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    /** Lo que el juego puede pedirle a la app: el aviso diario. */
    private class Puente {
        @JavascriptInterface public boolean estado() { return Aviso.activo(Juego.this); }
        @JavascriptInterface public void pon(boolean si) { runOnUiThread(() -> avisar(si)); }
        /** Textos en el idioma del juego y día (desde 1970) en que se recogió el último premio. */
        @JavascriptInterface public void textos(String j) {
            try {
                JSONObject o = new JSONObject(j);
                Aviso.datos(Juego.this).edit().putString("canal", o.getString("canal")).putString("titulo", o.getString("titulo"))
                    .putString("texto", o.getString("texto")).putString("racha", o.getString("racha")).putLong("cobrado", o.getLong("cobrado")).apply();
            } catch (JSONException e) { /* sin textos no hay aviso */ }
        }
        @JavascriptInterface public boolean prueba() { return Aviso.esPrueba(Juego.this); }
        @JavascriptInterface public void probar() { if (prueba()) Aviso.enDiezSegundos(Juego.this); }
    }

    private void avisar(boolean si) {
        Aviso.datos(this).edit().putBoolean("on", si).apply();
        if (!si || Aviso.permitido(this)) { cuenta(); return; }
        boolean falta = Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED;
        // Android muestra su pregunta una o dos veces; después solo se puede cambiar en los ajustes del teléfono
        if (falta && (!Aviso.datos(this).getBoolean("pedido", false) || shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS))) {
            Aviso.datos(this).edit().putBoolean("pedido", true).apply();
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
        } else {
            enAjustes = true;
            startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName()));
        }
    }
    @Override public void onRequestPermissionsResult(int n, String[] p, int[] r) { cuenta(); }
    /** Le dice al juego cómo quedó el aviso. Si Android no lo permite, queda apagado. */
    private void cuenta() {
        boolean si = Aviso.activo(this);
        if (!si) Aviso.datos(this).edit().putBoolean("on", false).apply();
        if (web != null) web.evaluateJavascript("window.avisoC&&avisoC(" + si + ")", null);
    }

    @Override protected void onStart() { super.onStart(); Aviso.visible = true; getSystemService(NotificationManager.class).cancel(Aviso.ID); }
    @Override protected void onStop() { super.onStop(); Aviso.visible = false; Aviso.alSalir(this); }

    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) completa(); }
    @Override protected void onPause() { super.onPause(); if (web != null) web.onPause(); }
    @Override protected void onResume() { super.onResume(); if (web != null) web.onResume(); if (enAjustes) { enAjustes = false; cuenta(); } }
    @Override protected void onDestroy() { if (web != null) { web.destroy(); web = null; } super.onDestroy(); }

    // el juego cierra lo que esté abierto; en el menú principal se sale de la app
    @SuppressWarnings({"deprecation", "GestureBackNavigation"})
    @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        web.evaluateJavascript("window.atras?window.atras():0", r -> { if ("0".equals(r)) moveTaskToBack(true); });
    }
}
