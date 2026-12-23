package org.shadowco.app;

import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.provider.Settings;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** Tableau de bord actif écran éteint : service au premier plan, et un battement régulier (« tick ») vers la page. */
@CapacitorPlugin(name = "KeepAlive")
public class KeepAlivePlugin extends Plugin {

    private static final long TICK_MS = 15000L;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable tick = new Runnable() {
        @Override
        public void run() {
            notifyListeners("tick", new JSObject());
            handler.postDelayed(this, TICK_MS);
        }
    };

    @PluginMethod
    public void start(PluginCall call) {
        try {
            Context context = getContext();
            Intent intent = new Intent(context, KeepAliveService.class);
            intent.putExtra(KeepAliveService.EXTRA_TITLE, call.getString("title"));
            intent.putExtra(KeepAliveService.EXTRA_TEXT, call.getString("text"));
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                context.startForegroundService(intent);
            } else {
                context.startService(intent);
            }
            handler.removeCallbacks(tick);
            handler.postDelayed(tick, TICK_MS);
            call.resolve();
        } catch (RuntimeException e) {
            call.reject("Service indisponible : " + e.getMessage());
        }
    }

    @PluginMethod
    public void stop(PluginCall call) {
        handler.removeCallbacks(tick);
        getContext().stopService(new Intent(getContext(), KeepAliveService.class));
        call.resolve();
    }

    /** L'application est-elle dispensée de l'optimisation de batterie ? */
    @PluginMethod
    public void battery(PluginCall call) {
        PowerManager power = (PowerManager) getContext().getSystemService(Context.POWER_SERVICE);
        JSObject result = new JSObject();
        result.put("ok", power.isIgnoringBatteryOptimizations(getContext().getPackageName()));
        call.resolve(result);
    }

    /** Ouvre la fenêtre Android qui demande à l'utilisateur d'autoriser l'activité en arrière-plan. */
    @PluginMethod
    public void askBattery(PluginCall call) {
        try {
            Intent intent = new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:" + getContext().getPackageName()));
            getActivity().startActivity(intent);
            call.resolve();
        } catch (RuntimeException e) {
            call.reject("Réglage indisponible : " + e.getMessage());
        }
    }

    @Override
    protected void handleOnDestroy() {
        handler.removeCallbacks(tick);
        getContext().stopService(new Intent(getContext(), KeepAliveService.class));
        super.handleOnDestroy();
    }
}
