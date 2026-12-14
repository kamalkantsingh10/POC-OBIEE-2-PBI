package obi2pbi.core;

import java.util.List;

/**
 * An application role of the repository (a {@code Group} object), with the roles nested inside it (Story
 * 10.3). What a role may do is in {@code security_rls}, which names the role by {@link #name}.
 */
public final class Role implements Row {

    public final String rowId;
    public final String rpdId;
    public final String name;
    public final String displayName;
    public final String description;
    /** The roles listed as nested in this one, as Row identifiers in source order; an unresolved entry is empty. */
    public final List<String> childRoleIds;

    public Role(String rowId, String rpdId, String name, String displayName, String description,
            List<String> childRoleIds) {
        this.rowId = rowId;
        this.rpdId = rpdId;
        this.name = name;
        this.displayName = displayName;
        this.description = description;
        this.childRoleIds = List.copyOf(childRoleIds);
    }

    @Override
    public String rowId() {
        return rowId;
    }

    @Override
    public String rpdId() {
        return rpdId;
    }
}
