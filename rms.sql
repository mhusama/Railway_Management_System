-- MySQL dump 10.13  Distrib 8.0.41, for Win64 (x86_64)
--
-- Host: localhost    Database: rms
-- ------------------------------------------------------
-- Server version	8.0.41

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admin`
--

DROP TABLE IF EXISTS `admin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin` (
  `admin_id` int NOT NULL AUTO_INCREMENT,
  `emp_id` int DEFAULT NULL,
  `password` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`admin_id`),
  UNIQUE KEY `emp_id` (`emp_id`),
  CONSTRAINT `admin_ibfk_1` FOREIGN KEY (`emp_id`) REFERENCES `employee` (`emp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin`
--

LOCK TABLES `admin` WRITE;
/*!40000 ALTER TABLE `admin` DISABLE KEYS */;
/*!40000 ALTER TABLE `admin` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `class`
--

DROP TABLE IF EXISTS `class`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `class` (
  `class_id` int NOT NULL AUTO_INCREMENT,
  `train_id` int DEFAULT NULL,
  `class_type` varchar(50) DEFAULT NULL,
  `Fare` int DEFAULT NULL,
  `No_of_Aisle` int DEFAULT NULL,
  `Seat_Per_Aisle` int DEFAULT NULL,
  PRIMARY KEY (`class_id`),
  KEY `train_id` (`train_id`),
  CONSTRAINT `class_ibfk_1` FOREIGN KEY (`train_id`) REFERENCES `train` (`train_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1011 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `class`
--

LOCK TABLES `class` WRITE;
/*!40000 ALTER TABLE `class` DISABLE KEYS */;
INSERT INTO `class` VALUES (1001,701,'AC',1200,4,12),(1002,701,'NON AC',800,4,12),(1003,702,'AC',1200,4,12),(1004,702,'NON AC',800,4,12),(1005,703,'AC',1200,4,12),(1006,703,'NON AC',800,4,12),(1007,704,'AC',1200,4,12),(1008,704,'NON AC',800,4,12),(1009,705,'AC',1200,4,12),(1010,705,'NON AC',800,4,12);
/*!40000 ALTER TABLE `class` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `controls`
--

DROP TABLE IF EXISTS `controls`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `controls` (
  `emp_id` int NOT NULL,
  `train_id` int NOT NULL,
  PRIMARY KEY (`emp_id`,`train_id`),
  KEY `train_id` (`train_id`),
  CONSTRAINT `controls_ibfk_1` FOREIGN KEY (`emp_id`) REFERENCES `employee` (`emp_id`),
  CONSTRAINT `controls_ibfk_2` FOREIGN KEY (`train_id`) REFERENCES `train` (`train_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `controls`
--

LOCK TABLES `controls` WRITE;
/*!40000 ALTER TABLE `controls` DISABLE KEYS */;
/*!40000 ALTER TABLE `controls` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `employee`
--

DROP TABLE IF EXISTS `employee`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `employee` (
  `emp_id` int NOT NULL AUTO_INCREMENT,
  `role` varchar(50) DEFAULT NULL,
  `f_name` varchar(50) DEFAULT NULL,
  `l_name` varchar(50) DEFAULT NULL,
  `mobile_no` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`emp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `employee`
--

LOCK TABLES `employee` WRITE;
/*!40000 ALTER TABLE `employee` DISABLE KEYS */;
/*!40000 ALTER TABLE `employee` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment`
--

DROP TABLE IF EXISTS `payment`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment` (
  `pay_date` date DEFAULT NULL,
  `paid_amt` decimal(10,2) DEFAULT NULL,
  `id` int NOT NULL,
  `ticket_id` int NOT NULL,
  PRIMARY KEY (`id`,`ticket_id`),
  KEY `ticket_id` (`ticket_id`),
  CONSTRAINT `payment_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`id`),
  CONSTRAINT `payment_ibfk_2` FOREIGN KEY (`ticket_id`) REFERENCES `ticket` (`ticket_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment`
--

LOCK TABLES `payment` WRITE;
/*!40000 ALTER TABLE `payment` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reaches`
--

DROP TABLE IF EXISTS `reaches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reaches` (
  `train_id` int NOT NULL,
  `station_no` int NOT NULL,
  `arrival_time` time NOT NULL,
  `Stop_No` int DEFAULT NULL,
  PRIMARY KEY (`train_id`,`station_no`,`arrival_time`),
  KEY `station_no` (`station_no`),
  CONSTRAINT `reaches_ibfk_1` FOREIGN KEY (`train_id`) REFERENCES `train` (`train_id`),
  CONSTRAINT `reaches_ibfk_2` FOREIGN KEY (`station_no`) REFERENCES `station` (`station_no`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reaches`
--

LOCK TABLES `reaches` WRITE;
/*!40000 ALTER TABLE `reaches` DISABLE KEYS */;
INSERT INTO `reaches` VALUES (701,101,'07:00:00',1),(701,101,'17:00:00',5),(701,105,'12:00:00',3),(701,107,'09:00:00',2),(701,107,'15:00:00',4),(702,101,'08:00:00',1),(702,101,'18:30:00',5),(702,103,'10:30:00',2),(702,103,'16:00:00',4),(702,106,'13:30:00',3),(703,101,'01:00:00',3),(703,102,'06:00:00',5),(703,102,'20:00:00',1),(703,107,'03:00:00',4),(703,107,'23:00:00',2),(704,101,'06:30:00',1),(704,101,'18:00:00',5),(704,104,'12:30:00',3),(704,108,'09:30:00',2),(704,108,'15:00:00',4),(705,101,'02:00:00',5),(705,101,'14:00:00',1),(705,102,'20:00:00',3),(705,103,'16:30:00',2),(705,103,'23:00:00',4);
/*!40000 ALTER TABLE `reaches` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary view structure for view `routes`
--

DROP TABLE IF EXISTS `routes`;
/*!50001 DROP VIEW IF EXISTS `routes`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `routes` AS SELECT 
 1 AS `train_id`,
 1 AS `train_name`,
 1 AS `image`,
 1 AS `route`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `seats`
--

DROP TABLE IF EXISTS `seats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `seats` (
  `Class_ID` int NOT NULL,
  `Aisle_No` char(1) NOT NULL,
  `Seat_No` int NOT NULL,
  `Date` date NOT NULL,
  `Is_Available` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`Seat_No`,`Aisle_No`,`Class_ID`,`Date`),
  KEY `class_id` (`Class_ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `seats`
--

LOCK TABLES `seats` WRITE;
/*!40000 ALTER TABLE `seats` DISABLE KEYS */;
INSERT INTO `seats` VALUES (1001,'A',1,'2025-07-08',1),(1001,'B',1,'2025-07-08',1),(1001,'C',1,'2025-07-08',1),(1001,'D',1,'2025-07-08',1),(1001,'A',2,'2025-07-08',1),(1001,'B',2,'2025-07-08',1),(1001,'C',2,'2025-07-08',1),(1001,'D',2,'2025-07-08',1),(1001,'A',3,'2025-07-08',1),(1001,'B',3,'2025-07-08',1),(1001,'C',3,'2025-07-08',1),(1001,'D',3,'2025-07-08',1),(1001,'A',4,'2025-07-08',1),(1001,'B',4,'2025-07-08',1),(1001,'C',4,'2025-07-08',1),(1001,'D',4,'2025-07-08',1),(1001,'A',5,'2025-07-08',1),(1001,'B',5,'2025-07-08',1),(1001,'C',5,'2025-07-08',1),(1001,'D',5,'2025-07-08',1),(1001,'A',6,'2025-07-08',1),(1001,'B',6,'2025-07-08',1),(1001,'C',6,'2025-07-08',1),(1001,'D',6,'2025-07-08',1),(1001,'A',7,'2025-07-08',1),(1001,'B',7,'2025-07-08',1),(1001,'C',7,'2025-07-08',1),(1001,'D',7,'2025-07-08',1),(1001,'A',8,'2025-07-08',1),(1001,'B',8,'2025-07-08',1),(1001,'C',8,'2025-07-08',1),(1001,'D',8,'2025-07-08',1),(1001,'A',9,'2025-07-08',1),(1001,'B',9,'2025-07-08',1),(1001,'C',9,'2025-07-08',1),(1001,'D',9,'2025-07-08',1),(1001,'A',10,'2025-07-08',1),(1001,'B',10,'2025-07-08',1),(1001,'C',10,'2025-07-08',1),(1001,'D',10,'2025-07-08',1);
/*!40000 ALTER TABLE `seats` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station`
--

DROP TABLE IF EXISTS `station`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `station` (
  `station_no` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) DEFAULT NULL,
  `city` varchar(50) DEFAULT NULL,
  `image` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`station_no`)
) ENGINE=InnoDB AUTO_INCREMENT=109 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station`
--

LOCK TABLES `station` WRITE;
/*!40000 ALTER TABLE `station` DISABLE KEYS */;
INSERT INTO `station` VALUES (101,'Kamalapur Railway Station','Dhaka','Dhaka.jpg'),(102,'Chattogram Railway Station','Chattogram','Chattogram.jpg'),(103,'Rajshahi Railway Station','Rajshahi','Rajshahi.jpg'),(104,'Khulna Railway Station','Khulna','Khulna.jpg'),(105,'Sylhet Railway Station','Sylhet','Sylhet.jpg'),(106,'Rangpur Railway Station','Rangpur','Rangpur.jpg'),(107,'Mymensingh Railway Station','Mymensingh','Mymensingh.jpg'),(108,'Barishal Junction','Barishal','Barishal.jpg');
/*!40000 ALTER TABLE `station` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `test`
--

DROP TABLE IF EXISTS `test`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `test` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `test`
--

LOCK TABLES `test` WRITE;
/*!40000 ALTER TABLE `test` DISABLE KEYS */;
/*!40000 ALTER TABLE `test` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ticket`
--

DROP TABLE IF EXISTS `ticket`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ticket` (
  `ticket_id` int NOT NULL AUTO_INCREMENT,
  `id` int DEFAULT NULL,
  `train_id` int DEFAULT NULL,
  `class_id` int DEFAULT NULL,
  `Seat_No` int DEFAULT NULL,
  `seat_col` varchar(5) DEFAULT NULL,
  `ticket_price` int DEFAULT NULL,
  PRIMARY KEY (`ticket_id`),
  KEY `seat_no` (`Seat_No`,`seat_col`,`class_id`),
  KEY `id` (`id`),
  KEY `train_id` (`train_id`),
  KEY `class_id` (`class_id`),
  CONSTRAINT `ticket_ibfk_2` FOREIGN KEY (`id`) REFERENCES `users` (`id`),
  CONSTRAINT `ticket_ibfk_3` FOREIGN KEY (`train_id`) REFERENCES `train` (`train_id`),
  CONSTRAINT `ticket_ibfk_4` FOREIGN KEY (`class_id`) REFERENCES `class` (`class_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ticket`
--

LOCK TABLES `ticket` WRITE;
/*!40000 ALTER TABLE `ticket` DISABLE KEYS */;
/*!40000 ALTER TABLE `ticket` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ticket_status`
--

DROP TABLE IF EXISTS `ticket_status`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ticket_status` (
  `id` int DEFAULT NULL,
  `waiting` varchar(10) DEFAULT NULL,
  `confirmed` varchar(10) DEFAULT NULL,
  `ticket_id` int NOT NULL,
  PRIMARY KEY (`ticket_id`),
  CONSTRAINT `ticket_status_ibfk_1` FOREIGN KEY (`ticket_id`) REFERENCES `ticket` (`ticket_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ticket_status`
--

LOCK TABLES `ticket_status` WRITE;
/*!40000 ALTER TABLE `ticket_status` DISABLE KEYS */;
/*!40000 ALTER TABLE `ticket_status` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `train`
--

DROP TABLE IF EXISTS `train`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `train` (
  `train_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) DEFAULT NULL,
  `image` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`train_id`)
) ENGINE=InnoDB AUTO_INCREMENT=706 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `train`
--

LOCK TABLES `train` WRITE;
/*!40000 ALTER TABLE `train` DISABLE KEYS */;
INSERT INTO `train` VALUES (701,'Subarna Express','train1.jpg'),(702,'Mohanagar Godhuli','train2.jpg'),(703,'Turna Nishitha','train3.jpg'),(704,'Silk City Express','train4.jpg'),(705,'Padma Express','train5.jpg');
/*!40000 ALTER TABLE `train` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `f_name` varchar(50) DEFAULT NULL,
  `l_name` varchar(50) DEFAULT NULL,
  `city` varchar(50) DEFAULT NULL,
  `area` varchar(50) DEFAULT NULL,
  `dob` date DEFAULT NULL,
  `mobile_no` varchar(20) DEFAULT NULL,
  `password` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'Musayeb','Usama','Dhaka','Dhanmondi','2002-06-01','01601781225','usama'),(2,'Musayeb','Usama','Dhaka','Dhanmondi','2002-06-01','01601781225','123');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `works_at`
--

DROP TABLE IF EXISTS `works_at`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `works_at` (
  `emp_id` int NOT NULL,
  `station_no` int NOT NULL,
  PRIMARY KEY (`emp_id`,`station_no`),
  KEY `station_no` (`station_no`),
  CONSTRAINT `works_at_ibfk_1` FOREIGN KEY (`emp_id`) REFERENCES `employee` (`emp_id`),
  CONSTRAINT `works_at_ibfk_2` FOREIGN KEY (`station_no`) REFERENCES `station` (`station_no`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `works_at`
--

LOCK TABLES `works_at` WRITE;
/*!40000 ALTER TABLE `works_at` DISABLE KEYS */;
/*!40000 ALTER TABLE `works_at` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Final view structure for view `routes`
--

/*!50001 DROP VIEW IF EXISTS `routes`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_unicode_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `routes` AS select `t`.`train_id` AS `train_id`,`t`.`name` AS `train_name`,`t`.`image` AS `image`,group_concat(`s`.`city` order by `r`.`arrival_time` ASC separator ' -> ') AS `route` from ((`reaches` `r` join `train` `t` on((`r`.`train_id` = `t`.`train_id`))) join `station` `s` on((`r`.`station_no` = `s`.`station_no`))) group by `t`.`train_id`,`t`.`name`,`t`.`image` order by `t`.`train_id` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-06-26 12:36:03
