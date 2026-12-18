#pragma once
// Devices with multiple inheritance. The hierarchy is given; write the functions at the end.

#include <memory>
#include <string>
#include <typeinfo>
#include <utility>
#include <vector>

namespace dojo {

class Device {
public:
    explicit Device(std::string id) : id_(std::move(id)) {}
    Device(const Device&) = delete;
    Device& operator=(const Device&) = delete;
    virtual ~Device() = default;
    [[nodiscard]] const std::string& id() const { return id_; }

private:
    std::string id_;
};

// `virtual` inheritance: a Thermostat has ONE Device part, shared by its Sensor and Actuator parts.
class Sensor : public virtual Device {
public:
    explicit Sensor(std::string id) : Device(std::move(id)) {}
    [[nodiscard]] virtual double read() const { return reading_; }
    void set_reading(double value) { reading_ = value; }

private:
    double reading_ = 0.0;
};

class Actuator : public virtual Device {
public:
    explicit Actuator(std::string id) : Device(std::move(id)) {}
    virtual void act(double target) { target_ = target; }
    [[nodiscard]] double target() const { return target_; }

private:
    double target_ = 0.0;
};

// The most derived class initialises the virtual base itself.
class Thermostat : public Sensor, public Actuator {
public:
    explicit Thermostat(const std::string& id) : Device(id), Sensor(id), Actuator(id) {}
};

using Devices = std::vector<std::unique_ptr<Device>>;

// ---- Yours -------------------------------------------------------------------------------

// Every device that is a Sensor (Thermostats included), in order.
inline std::vector<Sensor*> sensors(const Devices& devices) {
    std::vector<Sensor*> out;
    for (const auto& device : devices) {
        if (auto* sensor = dynamic_cast<Sensor*>(device.get())) {
            out.push_back(sensor);
        }
    }
    return out;
}

// Every device that is an Actuator (Thermostats included), in order.
inline std::vector<Actuator*> actuators(const Devices& devices) {
    std::vector<Actuator*> out;
    for (const auto& device : devices) {
        if (auto* actuator = dynamic_cast<Actuator*>(device.get())) {
            out.push_back(actuator);
        }
    }
    return out;
}

// The Actuator side of the same object, or nullptr (a cross-cast).
inline Actuator* as_actuator(Sensor& sensor) {
    return dynamic_cast<Actuator*>(&sensor);
}

// The exact dynamic type: "device", "sensor", "actuator", "thermostat", or "unknown".
inline std::string kind(const Device& device) {
    const std::type_info& type = typeid(device);
    if (type == typeid(Thermostat)) {
        return "thermostat";
    }
    if (type == typeid(Sensor)) {
        return "sensor";
    }
    if (type == typeid(Actuator)) {
        return "actuator";
    }
    if (type == typeid(Device)) {
        return "device";
    }
    return "unknown";
}

}  // namespace dojo
