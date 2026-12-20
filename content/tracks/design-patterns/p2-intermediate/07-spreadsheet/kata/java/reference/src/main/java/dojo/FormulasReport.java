package dojo;

public final class FormulasReport extends Report {
    public FormulasReport(Format format) {
        super(format);
    }

    @Override
    protected String cell(Sheet sheet, String name) {
        return sheet.input(name);
    }
}
