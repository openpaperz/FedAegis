x = 10:10:200;
my = [69.35,77.02,80.09,81.60,82.92,83.43,83.90,84.73,85.24,85.55,85.55,86.02,86.21,86.46,86.72,86.81,86.92,87.22,87.17,87.28];
my=my/100;
krum = [ 67.670,74.220,77.210,78.590,79.210,81.070,81.690,82.450,82.950,83.190,83.500,83.710,84.150,84.240,85.030,84.920,85.190,85.230,85.540,85.360 ]/100;
user  = [ 55.180,62.510,68.730,70.100,72.010,73.210,76.310,76.820,77.430,77.610,77.290,79.460,79.160,79.980,80.390,79.960,80.130,79.750,80.400,80.340 ]/100;
avg = [ 67.430,74.730,78.410,80.820,81.040,82.070,82.900,83.420,84.310,84.460,84.390,84.850,84.970,85.420,85.680,85.600,85.720,85.610,85.980,86.240 ]/100;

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

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.7, 0.885]); % Set the axis limits.
yticks(0.7:0.05:0.85); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/add_80_nonatt_test_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
