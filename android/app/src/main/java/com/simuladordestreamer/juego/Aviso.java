package com.simuladordestreamer.juego;

import android.Manifest;
import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;

/** Aviso diario: recuerda el premio de hoy si todavía no se recogió. Lo programa el propio teléfono, sin internet. */
public class Aviso extends BroadcastReceiver {
    static final int HORA = 19, ID = 1;
    private static final int MARGEN = 6, DESDE = 10, HASTA = 22;
    // días con aviso desde el primero: si la persona no vuelve, se deja de insistir
    private static final int[] DIAS = {0, 1, 2, 6};
    private static final String CANAL = "diario", PRUEBA = "prueba";
    static boolean visible;

    static SharedPreferences datos(Context c) { return c.getSharedPreferences("aviso", Context.MODE_PRIVATE); }
    static boolean esPrueba(Context c) { return c.getPackageName().endsWith(".prueba"); }

    static boolean permitido(Context c) {
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false;
        NotificationManager m = c.getSystemService(NotificationManager.class);
        NotificationChannel k = m.getNotificationChannel(CANAL);
        return m.areNotificationsEnabled() && (k == null || k.getImportance() != NotificationManager.IMPORTANCE_NONE);
    }
    static boolean activo(Context c) { return datos(c).getBoolean("on", false) && permitido(c); }

    /** Primer día con aviso: a seis horas o más de ahora y con el premio de ese día sin recoger. */
    static LocalDate primero(LocalDateTime ya, long cobrado) {
        LocalDate d = ya.toLocalDate();
        while (d.toEpochDay() <= cobrado || d.atTime(HORA, 0).isBefore(ya.plusHours(MARGEN))) d = d.plusDays(1);
        return d;
    }
    /** El próximo aviso que falta, o null si ya se mandaron todos. */
    static LocalDateTime proximo(LocalDateTime ya, LocalDate primero) {
        for (int n : DIAS) { LocalDateTime t = primero.plusDays(n).atTime(HORA, 0); if (t.isAfter(ya)) return t; }
        return null;
    }
    static boolean toca(LocalDateTime ya, long cobrado) {
        return ya.getHour() >= DESDE && ya.getHour() < HASTA && cobrado < ya.toLocalDate().toEpochDay();
    }

    /** Al salir del juego la cuenta empieza de nuevo. */
    static void alSalir(Context c) {
        LocalDate p = primero(LocalDateTime.now(), datos(c).getLong("cobrado", 0));
        datos(c).edit().putLong("primero", p.toEpochDay()).apply();
        programa(c);
    }
    static void programa(Context c) {
        AlarmManager a = c.getSystemService(AlarmManager.class);
        PendingIntent p = alarma(c, false);
        a.cancel(p);
        long f = datos(c).getLong("primero", 0);
        if (f == 0 || !datos(c).getBoolean("on", false)) return;
        LocalDateTime t = proximo(LocalDateTime.now(), LocalDate.ofEpochDay(f));
        if (t != null) a.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t.atZone(ZoneId.systemDefault()).toInstant().toEpochMilli(), p);
    }
    static void enDiezSegundos(Context c) {
        c.getSystemService(AlarmManager.class).setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, System.currentTimeMillis() + 10_000, alarma(c, true));
    }
    private static PendingIntent alarma(Context c, boolean prueba) {
        return PendingIntent.getBroadcast(c, prueba ? 1 : 0, new Intent(c, Aviso.class).putExtra(PRUEBA, prueba), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    @Override public void onReceive(Context c, Intent i) {
        // reinicio, actualización o cambio de hora: Android borra o descoloca la alarma, así que se pone otra vez
        if (i.getAction() != null) { programa(c); return; }
        boolean prueba = i.getBooleanExtra(PRUEBA, false) && esPrueba(c);
        if (prueba || !visible && toca(LocalDateTime.now(), datos(c).getLong("cobrado", 0))) muestra(c);
        if (!prueba) programa(c);
    }

    private static void muestra(Context c) {
        if (!activo(c)) return;
        SharedPreferences d = datos(c);
        // la racha solo vale si el último premio se recogió ayer
        boolean sigue = d.getLong("cobrado", 0) == LocalDate.now().toEpochDay() - 1;
        String t = d.getString("titulo", ""), x = d.getString(sigue ? "racha" : "texto", "");
        if (t.isEmpty()) return;
        NotificationManager m = c.getSystemService(NotificationManager.class);
        m.createNotificationChannel(new NotificationChannel(CANAL, d.getString("canal", t), NotificationManager.IMPORTANCE_DEFAULT));
        Intent abre = new Intent(c, Juego.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        m.notify(ID, new Notification.Builder(c, CANAL).setSmallIcon(R.drawable.aviso).setColor(c.getColor(R.color.fondo))
            .setContentTitle(t).setContentText(x).setStyle(new Notification.BigTextStyle().bigText(x)).setAutoCancel(true)
            .setContentIntent(PendingIntent.getActivity(c, 0, abre, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT)).build());
    }
}
