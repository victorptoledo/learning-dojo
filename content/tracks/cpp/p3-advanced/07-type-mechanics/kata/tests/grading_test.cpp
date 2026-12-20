#include <gtest/gtest.h>

#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include "describe.hpp"
#include "devices.hpp"
#include "text.hpp"

using dojo::Actuator;
using dojo::Device;
using dojo::Sensor;
using dojo::Thermostat;

namespace {

class Probe : public Sensor {
public:
  explicit Probe(const std::string &id) : Device(id), Sensor(id) {}
};

dojo::Devices fleet() {
  dojo::Devices devices;
  devices.push_back(std::make_unique<Sensor>("s1"));
  devices.push_back(std::make_unique<Thermostat>("t1"));
  devices.push_back(std::make_unique<Actuator>("a1"));
  devices.push_back(std::make_unique<Device>("d1"));
  devices.push_back(std::make_unique<Probe>("p1"));
  return devices;
}

template <class T> std::vector<std::string> ids(const std::vector<T *> &items) {
  std::vector<std::string> out;
  for (const T *item : items) {
    out.push_back(item->id());
  }
  return out;
}

} // namespace

TEST(Devices, AThermostatHasOneSharedDevicePart) {
  Thermostat thermostat("t9");
  const Sensor &as_sensor = thermostat;
  const Actuator &as_actuator = thermostat;
  EXPECT_EQ(&as_sensor.id(), &as_actuator.id());
  EXPECT_EQ(thermostat.id(), "t9");
}

TEST(Devices, SensorsAndActuatorsAreFoundWithDynamicCast) {
  const auto devices = fleet();
  EXPECT_EQ(ids(dojo::sensors(devices)),
            (std::vector<std::string>{"s1", "t1", "p1"}));
  EXPECT_EQ(ids(dojo::actuators(devices)),
            (std::vector<std::string>{"t1", "a1"}));
}

TEST(Devices, TheReturnedPointersAreUsable) {
  const auto devices = fleet();
  for (Actuator *actuator : dojo::actuators(devices)) {
    actuator->act(21.5);
  }
  auto *thermostat = dynamic_cast<Thermostat *>(devices[1].get());
  ASSERT_NE(thermostat, nullptr);
  EXPECT_DOUBLE_EQ(thermostat->target(), 21.5);
}

TEST(Devices, CrossCastFromSensorToActuator) {
  Thermostat thermostat("t2");
  Sensor &sensor = thermostat;
  Actuator *actuator = dojo::as_actuator(sensor);
  ASSERT_NE(actuator, nullptr);
  actuator->act(19.0);
  EXPECT_DOUBLE_EQ(thermostat.target(), 19.0);
  Sensor plain("s2");
  EXPECT_EQ(dojo::as_actuator(plain), nullptr);
}

TEST(Devices, KindIsTheExactDynamicType) {
  const auto devices = fleet();
  std::vector<std::string> kinds;
  for (const auto &device : devices) {
    kinds.push_back(dojo::kind(*device));
  }
  EXPECT_EQ(kinds, (std::vector<std::string>{"sensor", "thermostat", "actuator",
                                             "device", "unknown"}));
}

TEST(Describe, FullSpecialisations) {
  EXPECT_EQ(dojo::describe<int>(), "int");
  EXPECT_EQ(dojo::describe<bool>(), "bool");
  EXPECT_EQ(dojo::describe<double>(), "double");
  EXPECT_EQ(dojo::describe<std::string>(), "string");
  EXPECT_EQ(dojo::describe<char>(), "value");
}

TEST(Describe, PartialSpecialisationsCompose) {
  EXPECT_EQ(dojo::describe<int *>(), "pointer to int");
  EXPECT_EQ(dojo::describe<const int *>(), "pointer to const int");
  EXPECT_EQ(dojo::describe<int *const>(), "const pointer to int");
  EXPECT_EQ(dojo::describe<std::vector<std::string>>(), "vector of string");
  EXPECT_EQ((dojo::describe<std::map<std::string, std::vector<bool *>>>()),
            "map from string to vector of pointer to bool");
  EXPECT_EQ(dojo::describe<std::vector<char>>(), "vector of value");
}

namespace shop {
struct Money {
  long cents;
};
inline std::string to_text(const Money &money) {
  return std::to_string(money.cents / 100) + "." +
         (money.cents % 100 < 10 ? "0" : "") +
         std::to_string(money.cents % 100);
}
} // namespace shop

namespace other {
struct Opaque {};
} // namespace other

TEST(Text, BuiltInFallbacks) {
  EXPECT_EQ(dojo::text_of(42), "42");
  EXPECT_EQ(dojo::text_of(true), "true");
  EXPECT_EQ(dojo::text_of(std::string("hi")), "\"hi\"");
  EXPECT_EQ(dojo::text_of(std::vector<int>{1, 2, 3}), "[1, 2, 3]");
  EXPECT_EQ(dojo::text_of(std::vector<std::vector<int>>{{1}, {}, {2, 3}}),
            "[[1], [], [2, 3]]");
  EXPECT_EQ(dojo::text_of(std::optional<int>{}), "none");
  EXPECT_EQ(dojo::text_of(other::Opaque{}), "?");
}

TEST(Text, UserTypesPlugInThroughArgumentDependentLookup) {
  EXPECT_EQ(dojo::text_of(shop::Money{1205}), "12.05");
  EXPECT_EQ(dojo::text_of(std::vector<shop::Money>{{100}, {250}}),
            "[1.00, 2.50]");
  EXPECT_EQ(dojo::text_of(std::optional<shop::Money>{shop::Money{7}}), "0.07");
  EXPECT_EQ(dojo::text_of(std::vector<std::optional<std::string>>{
                std::string("a"), std::nullopt}),
            "[\"a\", none]");
}
