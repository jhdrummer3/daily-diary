// SPDX-License-Identifier: AGPL-3.0-or-later
package com.carolweeks.dailydiary;

import android.content.Context;
import android.util.AtomicFile;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import org.json.JSONException;
import org.json.JSONObject;

/** The app's private files: diary.json (locked) and settings.json. */
final class Files {
    static synchronized String read(Context c, String name) {
        try {
            return new String(new AtomicFile(new File(c.getFilesDir(), name)).readFully(), StandardCharsets.UTF_8);
        } catch (IOException e) {
            return "";
        }
    }

    static synchronized boolean write(Context c, String name, String text) {
        AtomicFile file = new AtomicFile(new File(c.getFilesDir(), name));
        FileOutputStream out = null;
        try {
            out = file.startWrite();
            out.write(text.getBytes(StandardCharsets.UTF_8));
            file.finishWrite(out);
            return true;
        } catch (IOException e) {
            if (out != null) file.failWrite(out);
            return false;
        }
    }

    static JSONObject settings(Context c) {
        try { return new JSONObject(read(c, "settings.json")); } catch (JSONException e) { return new JSONObject(); }
    }
}
