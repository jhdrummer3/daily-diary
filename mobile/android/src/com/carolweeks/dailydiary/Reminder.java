// SPDX-License-Identifier: AGPL-3.0-or-later
package com.carolweeks.dailydiary;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;
import java.util.Locale;
import org.json.JSONObject;

/** The daily reminder: a notification that comes across the top of the phone. */
public class Reminder extends BroadcastReceiver {
    private static final String RING = "com.carolweeks.dailydiary.RING";
    private static final String CHANNEL = "daily";
    private static final String FIRST_DAY = "2027-01-01";

    @Override
    public void onReceive(Context c, Intent i) {
        if (RING.equals(i.getAction())) {
            JSONObject s = Files.settings(c);
            String today = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
            if (s.optBoolean("reminder") && today.compareTo(FIRST_DAY) >= 0 && !today.equals(s.optString("last_written"))) show(c);
        }
        schedule(c);        // the next day, and after a restart, an update or a clock change
    }

    static void schedule(Context c) {
        AlarmManager alarms = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        PendingIntent ring = PendingIntent.getBroadcast(c, 1, new Intent(c, Reminder.class).setAction(RING),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        JSONObject s = Files.settings(c);
        if (!s.optBoolean("reminder")) { alarms.cancel(ring); return; }
        Calendar at = Calendar.getInstance();
        at.set(Calendar.HOUR_OF_DAY, s.optInt("hour", 20));
        at.set(Calendar.MINUTE, s.optInt("minute", 0));
        at.set(Calendar.SECOND, 0);
        at.set(Calendar.MILLISECOND, 0);
        if (at.getTimeInMillis() <= System.currentTimeMillis()) at.add(Calendar.DAY_OF_YEAR, 1);
        alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at.getTimeInMillis(), ring);
    }

    static void show(Context c) {
        NotificationManager m = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        m.createNotificationChannel(new NotificationChannel(CHANNEL, "Daily reminder", NotificationManager.IMPORTANCE_HIGH));
        PendingIntent open = PendingIntent.getActivity(c, 2, new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        m.notify(1, new Notification.Builder(c, CHANNEL).setSmallIcon(R.drawable.ic_note).setContentTitle("Keeper Keyring")
                .setContentText("Don't forget to write in your Diary today!").setContentIntent(open).setAutoCancel(true)
                .setCategory(Notification.CATEGORY_REMINDER).build());
    }
}
