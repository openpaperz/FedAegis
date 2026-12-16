% Mixed attack.
x = 0:10:200;
% lmy = [86.39, 86.5, 86.37, 86.15, 86.28, 86.26, 86.24, 86.29, 86.36, 86.25, 86.42, 86.58, 86.47, 86.62, 86.51, 86.54, 86.46, 86.55, 86.65, 86.65] /100;
lmy = [86.66,86.58,86.73,86.86,86.83,86.81,86.90,86.82,86.83,86.75,86.79,86.86,86.91,86.94,86.97,86.94,86.89,87.01,87.00,86.97]/100;
lkrum = [86.19, 86.25, 86.27, 86.28, 86.22, 86.18, 86.26, 86.24, 86.23, 86.22, 86.22, 86.27, 86.35, 86.35, 86.35, 86.29, 86.3, 86.31, 86.31, 86.31]/100 ;
% my = [0.4659 0.6916 0.7592 0.7987 0.8198 0.8258 0.8303 0.8387 0.8449 0.8483 0.8499 0.8527 0.856  0.8605 0.8612 0.8629 0.8629 0.8651 0.8647 0.8672 0.8681] ;
my = [46.59,69.09,76.42,79.20,80.64,82.12,83.20,83.67,84.06,84.50,84.86,85.30,85.63,85.80,85.83,86.14,86.28,86.41,86.66,86.79,86.97]/100;
krum = [0.2786 0.7071 0.7625 0.7878 0.8092 0.814  0.8231 0.831  0.8395 0.8442 0.8453 0.8492 0.8506 0.8554 0.8573 0.8583 0.8608 0.8612 0.8617 0.8622 0.8631] ;
user = [0.0652 0.1103 0.0992 0.0543 0.0881 0.0868 0.0973 0.1044 0.0749 0.1026 0.1465 0.0911 0.0543 0.0827 0.1111 0.0946 0.1011 0.0649 0.1016 0.0824 0.1217] ;
avg = [0.0946 0.1296 0.1422 0.135  0.1357 0.1046 0.1315 0.1458 0.1322 0.155 0.1422 0.1159 0.0827 0.0938 0.1488 0.1247 0.1834 0.1552 0.1872 0.1302 0.2168] ;
mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.
plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'east', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([1, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.02, 0.93]); % Set the axis limits.
yticks(0.15:0.15:0.9); % Set the tick positions.

positionB = [0.606, 0.67, 0.28, 0.14]; % [left, bottom, width, height]
% Create figure B.
axesB = axes('Position', positionB);

% Draw the desired plot in figure B.
x2 = 181:1:200;
plot(axesB, x2, lmy, '-', 'Color', mc, 'LineWidth', 1.5);
hold on; % Keep the current plot to add more elements.
plot(axesB, x2, lkrum, '-.', 'Color', kc, 'LineWidth', 1.5);

xlim([180.5, 201]); % Set the axis limits.
xticks(180:5:201); % Set the tick positions.
ylim([0.859, 0.871]); % Set the axis limits.
yticks(0.85:0.01:0.87); % Set the tick positions.
set(gca, 'FontSize', 10, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
% exportgraphics(gcf, './image/80_ratt_test_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;