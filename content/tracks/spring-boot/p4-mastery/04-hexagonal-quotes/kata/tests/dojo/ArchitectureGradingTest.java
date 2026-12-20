package dojo;

import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.annotation.Annotation;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.GenericArrayType;
import java.lang.reflect.Method;
import java.lang.reflect.ParameterizedType;
import java.lang.reflect.Type;
import java.lang.reflect.WildcardType;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.AnnotatedBeanDefinition;
import org.springframework.beans.factory.config.BeanDefinition;
import org.springframework.context.annotation.ClassPathScanningCandidateComponentProvider;

/** Ports and adapters: the domain depends on nothing, and the web does not know the carriers. */
class ArchitectureGradingTest {
    static List<Class<?>> classesIn(String pkg) throws ClassNotFoundException {
        ClassPathScanningCandidateComponentProvider scanner = new ClassPathScanningCandidateComponentProvider(false) {
            @Override
            protected boolean isCandidateComponent(AnnotatedBeanDefinition definition) {
                return true;
            }
        };
        scanner.addIncludeFilter((reader, factory) -> true);
        List<Class<?>> classes = new ArrayList<>();
        for (BeanDefinition definition : scanner.findCandidateComponents(pkg)) {
            classes.add(Class.forName(definition.getBeanClassName()));
        }
        return classes;
    }

    static void collect(Type type, Set<Class<?>> into) {
        if (type instanceof Class<?> c) {
            into.add(c.isArray() ? c.getComponentType() : c);
        } else if (type instanceof ParameterizedType p) {
            collect(p.getRawType(), into);
            Arrays.stream(p.getActualTypeArguments()).forEach(t -> collect(t, into));
        } else if (type instanceof GenericArrayType g) {
            collect(g.getGenericComponentType(), into);
        } else if (type instanceof WildcardType w) {
            Arrays.stream(w.getUpperBounds()).forEach(t -> collect(t, into));
            Arrays.stream(w.getLowerBounds()).forEach(t -> collect(t, into));
        }
    }

    /** The types a class names in its signatures, fields and annotations. */
    static Set<Class<?>> typesUsedBy(Class<?> c) {
        Set<Class<?>> used = new LinkedHashSet<>();
        collect(c.getGenericSuperclass(), used);
        Arrays.stream(c.getGenericInterfaces()).forEach(t -> collect(t, used));
        Arrays.stream(c.getAnnotations()).map(Annotation::annotationType).forEach(used::add);
        for (Field field : c.getDeclaredFields()) {
            collect(field.getGenericType(), used);
            Arrays.stream(field.getAnnotations()).map(Annotation::annotationType).forEach(used::add);
        }
        for (Constructor<?> constructor : c.getDeclaredConstructors()) {
            Arrays.stream(constructor.getGenericParameterTypes()).forEach(t -> collect(t, used));
            Arrays.stream(constructor.getAnnotations()).map(Annotation::annotationType).forEach(used::add);
        }
        for (Method method : c.getDeclaredMethods()) {
            collect(method.getGenericReturnType(), used);
            Arrays.stream(method.getGenericParameterTypes()).forEach(t -> collect(t, used));
            Arrays.stream(method.getAnnotations()).map(Annotation::annotationType).forEach(used::add);
        }
        return used;
    }

    static List<String> violations(String fromPackage, String... forbiddenPrefixes) throws ClassNotFoundException {
        List<String> found = new ArrayList<>();
        for (Class<?> c : classesIn(fromPackage)) {
            for (Class<?> used : typesUsedBy(c)) {
                for (String prefix : forbiddenPrefixes) {
                    if (used.getName().startsWith(prefix)) {
                        found.add(c.getSimpleName() + " -> " + used.getName());
                    }
                }
            }
        }
        return found;
    }

    @Test
    void the_domain_knows_no_framework() throws Exception {
        List<String> found = violations("dojo.quotes.domain", "org.springframework.", "jakarta.");
        assertTrue(found.isEmpty(), "the domain must be plain Java: " + found);
    }

    @Test
    void the_domain_does_not_depend_on_its_adapters() throws Exception {
        List<String> found = violations("dojo.quotes.domain", "dojo.quotes.adapters.", "dojo.quotes.web.", "dojo.quotes.config.");
        assertTrue(found.isEmpty(), "dependencies must point into the domain: " + found);
    }

    @Test
    void the_web_adapter_talks_only_to_the_domain() throws Exception {
        List<String> found = violations("dojo.quotes.web", "dojo.quotes.adapters.", "dojo.quotes.config.");
        assertTrue(found.isEmpty(), "the controller must not build or pick carriers: " + found);
    }
}
