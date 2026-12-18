#include <gtest/gtest.h>

#include <memory>
#include <string>
#include <vector>

#include "describe.hpp"
#include "devices.hpp"
#include "text.hpp"

TEST(Visible, AThermostatIsASensor) {
    dojo::Devices devices;
    devices.push_back(std::make_unique<dojo::Thermostat>("t1"));
    EXPECT_EQ(dojo::sensors(devices).size(), 1U);
}

TEST(Visible, DescribeAVector) {
    EXPECT_EQ(dojo::describe<std::vector<int>>(), "vector of int");
}

TEST(Visible, TextOfAList) {
    EXPECT_EQ(dojo::text_of(std::vector<int>{1, 2}), "[1, 2]");
}
