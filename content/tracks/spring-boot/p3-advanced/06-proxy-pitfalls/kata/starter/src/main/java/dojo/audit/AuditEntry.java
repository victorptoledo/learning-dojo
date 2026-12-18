package dojo.audit;

import java.util.List;

/**
 * @param method  "SimpleClassName.methodName" of the target class, such as "InventoryService.reserve"
 * @param args    the call's arguments
 * @param outcome "ok", or the simple name of the exception the call threw
 */
public record AuditEntry(String method, List<Object> args, String outcome) {
}
