package dojo;

public final class ValuesReport extends Report {
    public ValuesReport(Format format) {
        super(format);
    }

    @Override
    protected String cell(Sheet sheet, String name) {
        return Numbers.format(sheet.value(name));
    }
}
