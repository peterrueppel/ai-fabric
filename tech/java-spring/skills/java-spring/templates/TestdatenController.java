package ${basePackage}.shared.adapter.test;

import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** Nur für Systemtests: leert die Datenbank (H2). Existiert ausschließlich im Profil {@code e2e}. */
@RestController
@Profile("e2e")
public class TestdatenController {

    private final JdbcTemplate jdbc;

    public TestdatenController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @PostMapping("/test/reset")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void reset() {
        jdbc.execute("SET REFERENTIAL_INTEGRITY FALSE");
        jdbc.queryForList(
                        "SELECT table_name FROM information_schema.tables "
                                + "WHERE table_schema = 'PUBLIC' AND table_type = 'BASE TABLE'",
                        String.class)
                .forEach(tabelle -> jdbc.execute("TRUNCATE TABLE \"" + tabelle + "\""));
        jdbc.execute("SET REFERENTIAL_INTEGRITY TRUE");
    }
}
