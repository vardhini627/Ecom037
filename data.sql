-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: ecom037
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admindata`
--

DROP TABLE IF EXISTS `admindata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admindata` (
  `adminid` binary(16) NOT NULL,
  `admin_username` varchar(50) NOT NULL,
  `admin_useremail` varchar(50) NOT NULL,
  `admin_userpassword` varbinary(255) NOT NULL,
  `admin_useraddress` tinytext NOT NULL,
  `admin_profile_image` varchar(20) DEFAULT NULL,
  `admin_phone_no` varchar(12) DEFAULT NULL,
  `otp` char(6) DEFAULT NULL,
  `otp_expiry_time` datetime DEFAULT NULL,
  `account_status` enum('active','inactive') DEFAULT NULL,
  PRIMARY KEY (`adminid`),
  UNIQUE KEY `admin_useremail` (`admin_useremail`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admindata`
--

LOCK TABLES `admindata` WRITE;
/*!40000 ALTER TABLE `admindata` DISABLE KEYS */;
INSERT INTO `admindata` VALUES (_binary '\0M˜\ä¶\ñ‚\Ð¿\Ã\í','vish','vishnuvardhini@gmail.com',_binary '$2b$12$ryvogd.hYYKW7oPSQezOCeqdq0hnUruD9he3AwS.49rv6.tlUkXxm','jkc colony',NULL,NULL,'L7zY6w','2026-11-20 13:17:53','inactive'),(_binary '/…\à\ã\ñ‚\Ð¿\Ã\í','vardhini','vishnuvardhiniposa@gmail.com',_binary '$2b$12$giFljJlBS3mXcY5iv8glY.BiXo.bngb6x/fRA2Ol8ZmToTGQjqkoy','ABC colony Guntur',NULL,NULL,NULL,NULL,'active'),(_binary 'H>\ë\ä¶\ñ‚\Ð¿\Ã\í','Harshi','vardhiniposa@gmail.com',_binary '$2b$12$Td7QmUJDC3XOfVp7dymhOemMRGY4F4tG0/5ANkEC5I9kpqCyW9Qs.','RK colony',NULL,NULL,NULL,NULL,'active'),(_binary 'X\Ô\Êi\ä®\ñ‚\Ð¿\Ã\í','vishnu','adip52318@gmail.com',_binary '$2b$12$Pjs5xzQZu75bU3uDh6AxaOTtAZUa0LqBqt2fdn..lO4bxnDRMO2O2','abc colony',NULL,NULL,'F2tQ4u','2026-11-20 12:23:06','inactive');
/*!40000 ALTER TABLE `admindata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cart`
--

DROP TABLE IF EXISTS `cart`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cart` (
  `cart_id` binary(16) NOT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `userid` binary(16) DEFAULT NULL,
  `quantity` int DEFAULT NULL,
  PRIMARY KEY (`cart_id`),
  KEY `itemid` (`itemid`),
  KEY `userid` (`userid`),
  CONSTRAINT `cart_ibfk_1` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `cart_ibfk_2` FOREIGN KEY (`userid`) REFERENCES `userdata` (`userid`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cart`
--

LOCK TABLES `cart` WRITE;
/*!40000 ALTER TABLE `cart` DISABLE KEYS */;
/*!40000 ALTER TABLE `cart` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `items`
--

DROP TABLE IF EXISTS `items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `items` (
  `itemid` binary(16) NOT NULL,
  `itemname` varchar(255) NOT NULL,
  `item_description` longtext,
  `item_about` longtext,
  `item_price` decimal(20,4) NOT NULL,
  `item_stock` int unsigned DEFAULT '1',
  `item_imagename` varchar(20) NOT NULL,
  `item_category` enum('home_appliences','fashion','toys','Electronics','sports','groceries') DEFAULT NULL,
  `added_by` binary(16) NOT NULL,
  PRIMARY KEY (`itemid`),
  UNIQUE KEY `item_imagename` (`item_imagename`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `items_ibfk_1` FOREIGN KEY (`added_by`) REFERENCES `admindata` (`adminid`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `items`
--

LOCK TABLES `items` WRITE;
/*!40000 ALTER TABLE `items` DISABLE KEYS */;
INSERT INTO `items` VALUES (_binary 'd\ç\Î\ñ‚\Ð¿\Ã\í','smart spea','Amazon Echo Dot (5th Gen), smart speaker with Alexa+, vibrant sound, motion detection, temperature sensor, bluetooth, Black','5th (Latest) Generation Echo Dot-The best sounding Echo Dot yet with clearer vocals and deeper bass.\r\nJust ask Alexa to play music from Amazon Music, Spotify, Jio Saavn, Apple Music.(some apps may require subscription)\r\nVoice control Alexa compatible smart appliances like lights, ACs, TVs, geysers. Extend the experience to non-smart appliances smart using smart plugs (to be purchased separately).\r\nAutomatically turn on light when you enter the room or switch on the AC when it gets hot using in-built motion detection and temperature sensor. Set these experiences using routines feature in Alexa app.',5499.1500,3,'Y7zJ8u.jpg','Electronics',_binary 'H>\ë\ä¶\ñ‚\Ð¿\Ã\í'),(_binary '‹“\ÍW\ç\Í\ñ‚\Ð¿\Ã\í','oven','Pigeon Oven Toaster Grill (12381) 9 Liters OTG Without Rotisserie for Oven Toaster and Grill for Grilling and Baking Cakes (Grey)','About this item\r\nElegant design\r\nHigh quality shining knobs\r\nGlass door for convenient monitoring\r\n60 minutes timer with auto turn off and alarm\r\nAdjustable thermostat for temperature control 100-250 degree Celsius. Rotisserie Type: No',174.1200,4,'W2mZ2b.webp','home_appliences',_binary 'H>\ë\ä¶\ñ‚\Ð¿\Ã\í'),(_binary 'Ô³v\ç\ñ‚\Ð¿\Ã\í','handbag','A PUâ€‘leather and fabric tote bag blends crueltyâ€‘free faux leather with lightweight textile panels to create a stylish, durable, and practical everyday carry option.','This PUâ€‘leather and fabric tote is a durable, spacious everyday handbag with a zipper closure, large strap, and a broad sling belt included.',499.3400,3,'Q5gF5r.jpg','fashion',_binary 'H>\ë\ä¶\ñ‚\Ð¿\Ã\í'),(_binary 'ý`¾N\ç\Ì\ñ‚\Ð¿\Ã\í','teddybear','A teddy bear, or simply a teddy, is a plush toy designed to resemble a bear cub, typically small, soft, and huggable. The toy was named after Theodore \"Teddy\" Roosevelt, the 26th President of the United States, following a famous 1902 incident during a bear-hunting trip in Mississippi, where Roosevelt refused to shoot a captured bear.','A teddy bear is a soft, stuffed toy in the shape of a bear, often given as a gift or used for comfort.',940.3400,9,'N8bX7q.jpg','toys',_binary 'H>\ë\ä¶\ñ‚\Ð¿\Ã\í');
/*!40000 ALTER TABLE `items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `order_details_id` int NOT NULL AUTO_INCREMENT,
  `orderid` int unsigned DEFAULT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `itemname` longtext,
  `itemprice` decimal(10,2) DEFAULT NULL,
  `itemquantity` int DEFAULT NULL,
  `total` decimal(10,2) DEFAULT NULL,
  `itemcategory` enum('home_appliences','fashion','toys','Electronics','sports','grocery') DEFAULT NULL,
  `itemimage` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`order_details_id`),
  KEY `orderid` (`orderid`),
  KEY `itemid` (`itemid`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`orderid`) REFERENCES `orders` (`orderid`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,_binary 'd\ç\Î\ñ‚\Ð¿\Ã\í','smart spea',5499.15,2,10998.30,'Electronics','Y7zJ8u.jpg'),(2,2,_binary 'ý`¾N\ç\Ì\ñ‚\Ð¿\Ã\í','teddybear',940.34,1,940.34,'toys','N8bX7q.jpg'),(3,3,_binary '‹“\ÍW\ç\Í\ñ‚\Ð¿\Ã\í','oven',174.12,2,348.24,'home_appliences','W2mZ2b.webp');
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `orderid` int unsigned NOT NULL AUTO_INCREMENT,
  `razorpay_ordid` varchar(255) DEFAULT NULL,
  `razorpay_paymentid` varchar(255) DEFAULT NULL,
  `grand_total` decimal(20,4) DEFAULT NULL,
  `delivery` int DEFAULT NULL,
  `tax` decimal(10,2) DEFAULT NULL,
  `userid` binary(16) DEFAULT NULL,
  `sub_total` decimal(20,4) DEFAULT NULL,
  `status` varchar(10) DEFAULT 'paid',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`orderid`),
  KEY `userid` (`userid`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`userid`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'order_U5e2PT6I9aYJNy','pay_U5e3635ExVHyyy',11588.2100,40,549.91,_binary '|‡R&\é_\ñ©#¿\Ã\í',10998.3000,'paid','2026-11-28 20:59:32'),(2,'order_U74xTfXKIWiGdo','pay_U74yTxk9xmriZw',1027.3600,40,47.02,_binary '|‡R&\é_\ñ©#¿\Ã\í',940.3400,'paid','2026-12-02 11:58:42'),(3,'order_U7ReyTrqetnCgC','pay_U7RfHp5gsp3CEi',405.6500,40,17.41,_binary '|‡R&\é_\ñ©#¿\Ã\í',348.2400,'paid','2026-12-03 10:10:26');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userdata`
--

DROP TABLE IF EXISTS `userdata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userdata` (
  `userid` binary(16) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `useraddress` varchar(70) NOT NULL,
  `userphone` varchar(20) DEFAULT NULL,
  `userpassword` varbinary(255) NOT NULL,
  `usergender` enum('male','female','other') DEFAULT NULL,
  `otp` char(6) DEFAULT NULL,
  `otp_expiry_time` datetime DEFAULT NULL,
  `account_status` enum('active','inactive') DEFAULT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `useremail` (`useremail`),
  UNIQUE KEY `userphone` (`userphone`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userdata`
--

LOCK TABLES `userdata` WRITE;
/*!40000 ALTER TABLE `userdata` DISABLE KEYS */;
INSERT INTO `userdata` VALUES (_binary '|‡R&\é_\ñ©#¿\Ã\í','Vardhini','vishnuvardhiniposa@gmail.com','Amaravathi road, Guntur, Andhra Pradesh',NULL,_binary '$2b$12$WpmKDSpxYsJf.90vN5kma.nHWgtqNho/YpwZP0ABiMA1nDaTy7hMG',NULL,NULL,NULL,'active');
/*!40000 ALTER TABLE `userdata` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-03 13:01:05
