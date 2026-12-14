package obi2pbi.in.mds;

import java.util.ArrayList;
import java.util.List;
import obi2pbi.core.Identifiers;
import obi2pbi.core.Role;
import obi2pbi.in.xml.XmlNode;

/**
 * Reads {@code Group} files (application roles). Since Story 10.3 each named role is a row of
 * {@code roles}: its name, display name, description and the roles nested inside it. Its name also reaches
 * {@code security_rls.role} through the privilege packages that point at it.
 *
 * <p>A role with no name is passed over without an error, as in the reference implementation.
 *
 * <p>The display name and guid of a role that holds a privilege package are also read by
 * {@link PrivilegePackageReader}, which follows the package's link to the role (deliberate difference 27).
 *
 * <p>Not read, and therefore reported in {@code unparsed.csv}: the guid of a role no privilege package
 * with a query privilege points at.
 */
public final class GroupReader implements ObjectReader {

    private static final String GROUP = "Group";

    @Override
    public String objectType() {
        return GROUP;
    }

    @Override
    public void bind(XmlNode root, ReadContext context) {
        String name = root.attr("name");
        if (name.isEmpty()) {
            return;
        }
        String rowId = context.makeId(root, GROUP, Identifiers.SECURITY, name);
        if (rowId != null) {
            context.index.bind(root, rowId);
        }
    }

    @Override
    public void read(XmlNode root, ReadContext context) {
        String rowId = context.index.identifierOf(root);
        if (rowId == null) {
            return;
        }
        List<String> children = new ArrayList<>();
        XmlNode list = root.firstChild("RefChildGroups");
        if (list != null) {
            for (XmlNode ref : list.children("RefGroup")) {
                children.add(context.index.resolve(ref.attr("groupRef")));
            }
        }
        XmlNode description = root.firstChild("Description");
        context.estate.roles.add(new Role(rowId, context.rpdId, root.attr("name"), root.attr("displayName"),
                description == null ? "" : description.text(), children));
        context.parsed(GROUP);
    }
}
