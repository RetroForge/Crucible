package smoke;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import org.bukkit.plugin.java.JavaPlugin;

/** Verifies the Bukkit API and asks the running Forge loader which mods are active. */
public final class CrucibleSmoke extends JavaPlugin {
    @Override
    public void onEnable() {
        getLogger().info("Bukkit API ready: " + getServer().getBukkitVersion());
        try {
            Class<?> loaderClass = Class.forName("cpw.mods.fml.common.Loader");
            Object loader = loaderClass.getMethod("instance").invoke(null);
            Iterable<?> mods = (Iterable<?>) loaderClass.getMethod("getActiveModList").invoke(loader);
            Method getModId = Class.forName("cpw.mods.fml.common.ModContainer").getMethod("getModId");
            List<String> ids = new ArrayList<String>();
            for (Object mod : mods) ids.add((String) getModId.invoke(mod));
            Collections.sort(ids);
            getLogger().info("Active Forge mods: " + String.join(",", ids));
        } catch (ReflectiveOperationException error) {
            throw new IllegalStateException("Cannot inspect the running Forge loader", error);
        }
    }
}
